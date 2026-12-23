import os,sys
from pathlib import Path
root=Path(os.environ.get('KOKORO_DIR','.'))
import soundfile as sf
from kokoro_onnx import Kokoro
import onnxruntime as rt
opt=rt.SessionOptions()
opt.intra_op_num_threads=3
opt.add_session_config_entry('session.intra_op.allow_spinning','0')
session=rt.InferenceSession(str(root/'kokoro-v1.0.onnx'),opt,providers=['CPUExecutionProvider'])
k=Kokoro.from_session(session,str(root/'voices-v1.0.bin'))
for voice in sys.argv[1:]:
 for i,l in enumerate(Path('lines.txt').read_text().splitlines()):
  if not l or i==32:continue
  p=Path(f'audio/{voice}-{i:02}.wav')
  if p.exists():continue
  print(p,flush=True)
  x,sr=k.create(l,voice=voice,speed=.98,lang='en-gb' if voice.startswith('b') else 'en-us')
  sf.write(p,x,sr)
