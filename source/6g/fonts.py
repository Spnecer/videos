from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
for src,out,w in [('inter','reg',455),('inter','bold',670),('inter','black',820),('sourceserif4','book',520)]:
 f=TTFont('fonts/'+src+'.ttf')
 instantiateVariableFont(f,{'opsz':32,'wght':w},inplace=True)
 f.save('fonts/'+out+'.ttf')
