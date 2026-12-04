"""Testa os módulos de produção com somente periféricos e relógio substituídos."""
from virtual_hal import install, reset, clock, Pin, PWM, BLE
install()
from dabble_protocol import FrameParser, decode_gamepad
from hardware import MotorHardware
from ble_dabble import DabbleBLE
from app import RobotApp
import config

DEFAULT_COMMAND_TIMEOUT_MS = config.COMMAND_TIMEOUT_MS

def packet(direction=0, buttons=0, mode=1):
    return bytes((255,1,mode,1,2,buttons,direction,0))

def setup(command_timeout_ms=DEFAULT_COMMAND_TIMEOUT_MS):
    config.COMMAND_TIMEOUT_MS = command_timeout_ms
    reset()
    hardware=MotorHardware()
    radio=BLE()
    link=DabbleBLE(radio)
    app=RobotApp(hardware,link)
    radio.connect();app.step()
    return app,hardware,radio,link

def send(app,radio,direction=0,buttons=0,mode=1):
    radio.write(packet(direction,buttons,mode));app.step()

def stopped(hw):
    assert hw.left.speed==hw.right.speed==0
    assert PWM.instances[14].duty==PWM.instances[32].duty==0

def test_only_six_control_pins_no_motor3_gpio():
    app,hw,radio,_=setup()
    assert set(Pin.pins)=={14,27,26,25,33,32}
    assert all(value==0 for value in Pin.pins.values())
    assert not hasattr(config,'EXTRA')
    assert not hasattr(hw,'extra')

def test_neutral_required_before_motion():
    app,hw,radio,_=setup()
    send(app,radio,1);stopped(hw)
    send(app,radio);send(app,radio,1)
    assert hw.left.speed==hw.right.speed==-30

def test_eight_digital_directions():
    for direction,expected in ((1,(-30,-30)),(2,(30,30)),(4,(-30,30)),(8,(30,-30)),
                               (5,(-30,0)),(9,(0,-30)),(6,(0,30)),(10,(30,0))):
        app,hw,radio,_=setup();send(app,radio);send(app,radio,direction)
        assert (hw.left.speed,hw.right.speed)==expected

def test_release_stops_wheels():
    app,hw,radio,_=setup();send(app,radio);send(app,radio,1);send(app,radio);stopped(hw)

def test_conflicting_directions_are_neutral():
    app,hw,radio,_=setup();send(app,radio);send(app,radio,15);stopped(hw)

def test_start_is_ignored_and_face_buttons_never_control_motor3():
    for buttons in (1,4,8,16,32,4|8|16|32):
        app,hw,radio,_=setup();send(app,radio);send(app,radio,0,buttons)
        if buttons in (1,4|8|16|32):
            stopped(hw)
        send(app,radio,1,buttons)
        clock.advance(config.REVERSE_DELAY_MS);app.step()
        assert hw.left.speed==hw.right.speed==-30
        assert 23 not in Pin.pins

def test_select_stops_and_requires_neutral():
    app,hw,radio,_=setup();send(app,radio);send(app,radio,1)
    send(app,radio,1,2);stopped(hw)
    send(app,radio,1);stopped(hw)
    send(app,radio);send(app,radio,1)
    assert hw.left.speed==-30

def test_timeout_exact_750ms_and_rearm():
    app,hw,radio,_=setup(command_timeout_ms=750);send(app,radio);send(app,radio,1)
    clock.advance(749);app.step();assert hw.left.speed==-30
    clock.advance(1);app.step();stopped(hw)
    send(app,radio,1);stopped(hw)
    send(app,radio);send(app,radio,1);assert hw.left.speed==-30

def test_late_command_does_not_hide_timeout():
    app,hw,radio,_=setup(command_timeout_ms=750);send(app,radio);send(app,radio,1)
    clock.advance(751);send(app,radio,1);stopped(hw)

def test_periodic_valid_commands_keep_moving():
    app,hw,radio,_=setup();send(app,radio)
    for _ in range(20):
        send(app,radio,1);clock.advance(100);app.step();assert hw.left.speed==-30

def test_noise_does_not_renew_command():
    app,hw,radio,_=setup(command_timeout_ms=750);send(app,radio);send(app,radio,1)
    for _ in range(4):
        clock.advance(200);radio.write(b'invalid');app.step()
    stopped(hw)

def test_foreign_and_invalid_frames_do_not_renew_command():
    for data in (bytes.fromhex('ff00030000'),packet(0,64),packet(255,0,2)):
        app,hw,radio,_=setup(command_timeout_ms=750);send(app,radio);send(app,radio,1)
        for _ in range(4):clock.advance(200);radio.write(data);app.step()
        stopped(hw)

def test_disconnect_stops_and_restarts_advertising():
    app,hw,radio,_=setup();send(app,radio);send(app,radio,1)
    radio.disconnect();app.step();stopped(hw)
    assert not app.robot.armed and len(radio.advertisements)==2

def test_reconnect_discards_old_commands():
    app,hw,radio,_=setup();send(app,radio);send(app,radio,1)
    radio.write(packet(1));radio.disconnect();radio.connect();app.step();stopped(hw)
    assert app.robot.last_command is None
    send(app,radio,1);stopped(hw)
    send(app,radio);send(app,radio,1);assert hw.left.speed==-30

def test_rx_overflow_stops():
    app,hw,radio,_=setup();send(app,radio);send(app,radio,1)
    radio.write(packet(1)*40);app.step();stopped(hw)
    send(app,radio,1);stopped(hw)
    send(app,radio);send(app,radio,1);assert hw.left.speed==-30

def test_second_client_cannot_control():
    app,hw,radio,_=setup();send(app,radio)
    radio.connect(2);assert 2 in radio.disconnections
    radio.write(packet(1),connection=2);app.step();stopped(hw)

def test_fragmented_and_concatenated_packets():
    app,hw,radio,_=setup();send(app,radio)
    for value in packet(1):radio.write(bytes((value,)));app.step()
    assert hw.left.speed==-30
    radio.write(packet()+packet(1)+packet());app.step();stopped(hw)

def test_partial_frame_expires():
    parser=FrameParser();assert parser.feed(packet(1)[:6],0)==[]
    assert parser.feed(packet(1)[6:],251)==[]
    assert len(parser.feed(packet(),252))==1

def test_foreign_payload_cannot_inject_gamepad():
    parser=FrameParser()
    frames=parser.feed(bytes((255,2,1,1,8))+packet(1)+bytes((0,)),0)
    assert len(frames)==1 and decode_gamepad(frames[0]) is None

def test_invalid_headers_recover():
    for junk in (bytes.fromhex('ff12010000'),bytes.fromhex('ff010105'),bytes.fromhex('ff01010121')):
        frames=FrameParser().feed(junk+packet(),0)
        assert decode_gamepad(frames[-1])==(1,0,0)

def test_reserved_bits_invalid_modes_and_angles():
    for data in (packet(16),packet(0,64),packet(255,0,2),packet(0,0,4)):
        frames=FrameParser().feed(data,0)
        assert not frames or decode_gamepad(frames[0]) is None

def test_parser_memory_bounded_under_noise():
    parser=FrameParser();v=31
    for _ in range(3000):
        v=(v*73+41)%256;parser.feed(bytes((v,)),0)
        assert len(parser.buffer)<=parser.MAX_FRAME
    assert len(parser.feed(packet(),251))==1

def test_joystick_and_accelerometer_axes():
    for mode in (2,3):
        for angle,expected in ((0,(60,-60)),(90,(-60,-60)),(180,(-60,60)),(270,(60,60))):
            app,hw,radio,_=setup();send(app,radio,mode=mode)
            send(app,radio,((angle//15)<<3)|7,mode=mode)
            assert (hw.left.speed,hw.right.speed)==expected

def test_joystick_deadzone_and_proportional_speed():
    app,hw,radio,_=setup();send(app,radio,mode=2)
    send(app,radio,(6<<3)|3,mode=2)
    assert -60<hw.left.speed<0 and hw.left.speed==hw.right.speed
    send(app,radio,1,mode=2);stopped(hw)

def test_reverse_delay_and_pwm_zero():
    app,hw,radio,_=setup();send(app,radio);send(app,radio,1)
    Pin.events[:]=[];send(app,radio,2);stopped(hw)
    assert Pin.events[0]==('pwm',14,0)
    clock.advance(29);app.step();stopped(hw)
    clock.advance(1);app.step();assert hw.left.speed==hw.right.speed==30

def test_wheel_pin_mapping_and_inversion():
    previous=config.INVERT_LEFT
    try:
        config.INVERT_LEFT=True
        app,hw,radio,_=setup();send(app,radio);send(app,radio,1)
        assert hw.left.speed==30 and hw.right.speed==-30
        assert (Pin.pins[27],Pin.pins[26],Pin.pins[25],Pin.pins[33])==(1,0,0,1)
    finally:config.INVERT_LEFT=previous

def test_ticks_wrap_does_not_break_timeout():
    app,hw,radio,_=setup(command_timeout_ms=750);clock.now=clock.MOD-100
    send(app,radio);send(app,radio,1);clock.advance(750);app.step();stopped(hw)

def test_nimble_without_rxbuf_option():
    class NativeBLE(BLE):
        def config(self,**kwargs):
            if 'rxbuf' in kwargs:raise ValueError('unknown config param')
            super().config(**kwargs)
    radio=NativeBLE();link=DabbleBLE(radio)
    assert radio.on and radio.buffer_size==256
    link.close()

def test_advertised_name_uuid_and_packet_sizes():
    _,_,radio,_=setup()
    _,payload=radio.advertisements[0]
    assert len(payload['adv_data'])<=31 and len(payload['resp_data'])<=31
    assert b'RoboESP32' in payload['resp_data']
    assert radio.services[0][0].value.lower().startswith('6e400001')

def test_board_identity_reply():
    app,_,radio,_=setup();radio.write(bytes.fromhex('ff00030000'));app.step()
    assert radio.notifications[-1][2]==bytes.fromhex('ff000301040601050100')

def test_close_disables_wheels_and_ble():
    app,hw,radio,_=setup();send(app,radio);send(app,radio,1);app.close()
    stopped(hw);assert not radio.on

def test_main_exception_closes_outputs():
    import app as module
    _,hw,radio,link=setup();radio.write(packet()+packet(1))
    previous=(module.MotorHardware,module.DabbleBLE,module.sleep_ms)
    def stop_loop(ms):
        assert hw.left.speed==-30
        raise KeyboardInterrupt()
    try:
        module.MotorHardware=lambda:hw;module.DabbleBLE=lambda:link;module.sleep_ms=stop_loop
        try:module.run()
        except KeyboardInterrupt:pass
        stopped(hw);assert not radio.on
    finally:module.MotorHardware,module.DabbleBLE,module.sleep_ms=previous

def test_held_digital_button_persists_until_release_without_repeated_packets():
    for direction,expected in ((1,(-30,-30)),(2,(30,30)),(4,(-30,30)),(8,(30,-30))):
        app,hw,radio,_=setup();send(app,radio);send(app,radio,direction)
        for delay in (749,1,4250,25000):
            clock.advance(delay);app.step()
            assert (hw.left.speed,hw.right.speed)==expected
        send(app,radio);stopped(hw)

def test_held_analog_state_persists_until_neutral():
    for mode in (2,3):
        app,hw,radio,_=setup();send(app,radio,mode=mode)
        send(app,radio,(6<<3)|7,mode=mode)
        clock.advance(30000);app.step()
        assert hw.left.speed==hw.right.speed==-60
        send(app,radio,0,mode=mode);stopped(hw)

def test_disconnect_and_select_stop_after_long_hold_and_require_neutral():
    for stop_kind in ('disconnect','select'):
        app,hw,radio,_=setup();send(app,radio);send(app,radio,1)
        clock.advance(30000);app.step();assert hw.left.speed==-30
        if stop_kind=='disconnect':
            radio.disconnect();app.step();stopped(hw)
            radio.connect();app.step()
        else:
            send(app,radio,1,2);stopped(hw)
        send(app,radio,1);stopped(hw)
        send(app,radio);send(app,radio,1);assert hw.left.speed==-30

def test_fast_face_buttons_eight_directions_and_pwm():
    for buttons,expected in ((4,(-100,-100)),(16,(100,100)),(32,(-100,100)),(8,(100,-100)),
                             (4|32,(-100,0)),(4|8,(0,-100)),(16|32,(0,100)),(16|8,(100,0))):
        app,hw,radio,_=setup();send(app,radio);send(app,radio,0,buttons)
        assert (hw.left.speed,hw.right.speed)==expected
        assert PWM.instances[14].duty==abs(expected[0])*65535//100
        assert PWM.instances[32].duty==abs(expected[1])*65535//100
        assert 23 not in Pin.pins

def test_fast_buttons_require_initial_neutral_and_select_rearm():
    app,hw,radio,_=setup();send(app,radio,0,4);stopped(hw)
    send(app,radio);send(app,radio,0,4);assert hw.left.speed==hw.right.speed==-100
    send(app,radio,0,4|2);stopped(hw)
    send(app,radio,0,4);stopped(hw)
    send(app,radio);send(app,radio,0,4);assert hw.left.speed==hw.right.speed==-100

def test_arrows_have_priority_and_speed_changes_while_held():
    app,hw,radio,_=setup();send(app,radio);send(app,radio,0,4)
    assert hw.left.speed==hw.right.speed==-100
    send(app,radio,1,4);assert hw.left.speed==hw.right.speed==-30
    assert PWM.instances[14].duty==PWM.instances[32].duty==30*65535//100
    send(app,radio,0,4);assert hw.left.speed==hw.right.speed==-100
    send(app,radio);stopped(hw)

def test_conflicting_slow_and_fast_commands_cancel_axes():
    for direction,buttons in ((3,4),(12,4),(15,4),(0,4|16),(0,32|8),(0,4|16|32|8)):
        app,hw,radio,_=setup();send(app,radio);send(app,radio,direction,buttons);stopped(hw)

def test_fast_hold_release_disconnect_and_select_stop():
    for buttons,expected in ((4,(-100,-100)),(16,(100,100)),(32,(-100,100)),(8,(100,-100))):
        for stop_kind in ('release','disconnect','select'):
            app,hw,radio,_=setup();send(app,radio);send(app,radio,0,buttons)
            clock.advance(30000);app.step();assert (hw.left.speed,hw.right.speed)==expected
            if stop_kind=='disconnect':
                radio.disconnect();app.step()
            elif stop_kind=='select':
                send(app,radio,0,buttons|2)
            else:
                send(app,radio)
            stopped(hw)

def test_face_buttons_do_not_override_analog_modes():
    for mode in (2,3):
        app,hw,radio,_=setup();send(app,radio,mode=mode)
        send(app,radio,(6<<3)|7,4,mode=mode)
        assert hw.left.speed==hw.right.speed==-60
        send(app,radio,0,4,mode=mode);stopped(hw)

def run_all():
    names=sorted(n for n in globals() if n.startswith('test_'))
    for name in names:
        globals()[name]();print('PASS',name)
    print('RESULT: %d/%d passed'%(len(names),len(names)))
    return len(names)

if __name__=='__main__':run_all()
