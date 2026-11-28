// MicroPython 1.27.0 oficial, recuperado do pacote de simulação anterior.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {loadMicroPython} from './vendor/micropython.mjs';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
try {
  const mp=await loadMicroPython({heapsize:2*1024*1024});
  for(const folder of ['firmware','tests'])for(const name of fs.readdirSync(path.join(root,folder)))
    if(name.endsWith('.py'))mp.FS.writeFile('/'+name,fs.readFileSync(path.join(root,folder,name)));
  mp.runPython("import sys; print(sys.version); import test_robot; test_robot.run_all()");
}catch(error){console.error(error.message);process.exitCode=1;}
