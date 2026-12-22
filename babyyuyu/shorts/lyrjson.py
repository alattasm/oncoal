import sys,subprocess,json,numpy as np
from faster_whisper import WhisperModel
d=sys.argv[1]
m=WhisperModel('small.en',compute_type='int8')
subprocess.run(['ffmpeg','-v','error','-y','-i',d+'/song.mp3','-ac','1','-ar','16000','-f','f32le',d+'/song.f32'])
a=np.fromfile(d+'/song.f32',dtype=np.float32)
seg,_=m.transcribe(a,word_timestamps=True,vad_filter=False)
out=[[ [w.start,w.end,w.word.strip()] for w in s.words] for s in seg]
json.dump(out,open(d+'/lyr.json','w'))
for s in out: print(' '.join(f'{w[0]:.1f}:{w[2]}' for w in s))
