import lxml.html, lxml.etree as ET, re, sys
raw=open(sys.argv[1] if len(sys.argv)>1 else '/home/claude/src/source.html','rb').read().decode('cp1252',errors='replace')
doc=lxml.html.document_fromstring(raw)
# remove imt styles/templates/scripts
for el in doc.xpath('//style|//script|//template|//noscript|//link|//meta'):
    el.drop_tree()
for el in doc.xpath('//*[@id="immersive-translate-browser-popup"]|//*[@id="mount"]|//*[starts-with(@class,"immersive")]|//*[starts-with(@class,"imt")]'):
    el.drop_tree()
for el in doc.iter():
    if not isinstance(el.tag,str): continue
    for a in list(el.attrib):
        if a.startswith('data-imt') or a.startswith('imt-') or a.startswith('data-immersive'):
            del el.attrib[a]
html=doc.getroottree().getroot()
for a in list(html.attrib): del html.attrib[a]
# akamai pixel img
for img in doc.xpath('//img'):
    if 'akam' in (img.get('src') or '') : img.drop_tree()
# rewrite image paths to relative folder name
head=doc.find('head')
if head is None:
    head=ET.SubElement(html,'head'); html.insert(0,head)
m=ET.Element('meta'); m.set('charset','utf-8'); head.insert(0,m)
# number runs
n=0
for f in doc.iter('font'):
    p=f.getparent()
    if p is not None and p.tag=='div' and 'position:absolute' in (f.get('style') or ''):
        f.set('data-r',str(n)); n+=1
print('runs',n)
open('clean.html','w',encoding='utf-8').write('<!DOCTYPE html>\n'+lxml.html.tostring(doc,encoding='unicode'))
