#!/usr/bin/env python3
"""重建霞鹜文楷子集：python3 scripts/build-wenkai-font.py <LXGWWenKaiGB-Regular.ttf 路径>
官方字体 https://github.com/lxgw/LxgwWenkaiGB （OFL 1.1）。新文章用字超出子集时重跑。"""
import os, glob, subprocess, pathlib
root=pathlib.Path.home()/"workspace/blog-redo"
# collect site chars from content + src text
chars=set()
for p in glob.glob(str(root/"src/**/*"), recursive=True):
    if os.path.isfile(p) and p.rsplit('.',1)[-1] in ('md','mdx','astro','ts','css','json'):
        chars|=set(pathlib.Path(p).read_text(errors='ignore'))
# GB2312 level-1 hanzi
lvl1=set()
for hi in range(0xB0,0xD8):
    for lo in range(0xA1,0xFF):
        try: lvl1.add(bytes([hi,lo]).decode('gb2312'))
        except: pass
ascii_punct=set(chr(i) for i in range(0x20,0x7F))|set("，。、；：？！·…—「」『』﹝﹞（）【】《》〈〉“”‘’～％℃°→←↑↓★☆♡♥♪✿桜非存の")
site={c for c in chars if ord(c)>0x7F}
tierA=sorted(site|ascii_punct)
rest=sorted((lvl1|ascii_punct)-set(tierA))
# split rest into 4 codepoint chunks
chunks=[tierA]+[rest[i::4] for i in range(4)]  # interleaved? no: use contiguous below
chunks=[tierA]+[rest[i*len(rest)//4:(i+1)*len(rest)//4] for i in range(4)]
out=root/"public/fonts/lxgw-wenkai-gb"; out.mkdir(parents=True,exist_ok=True)
css=[]
for i,ch in enumerate(chunks):
    txt=''.join(ch)
    name=f"wenkai-{i}.woff2"
    subprocess.run(["python3","-m","fontTools.subset",__import__("sys").argv[1],
      f"--output-file={out/name}","--flavor=woff2",f"--text={txt}",
      "--layout-features=*","--no-hinting","--desubroutinize"],check=True)
    ranges=','.join(f"U+{ord(c):X}" for c in ch if ord(c)>0x7F)
    css.append(f'@font-face{{font-family:"LXGW WenKai GB";src:url("/blog/fonts/lxgw-wenkai-gb/{name}")format("woff2");font-weight:400;font-style:normal;font-display:swap;unicode-range:{ranges};}}')
    print(name,len(ch),os.path.getsize(out/name))
# ASCII in tierA without unicode-range restriction issue: add basic range to first face
css[0]=css[0].replace('unicode-range:','unicode-range:U+20-7E,')
css=[c.replace('url("/blog/fonts/lxgw-wenkai-gb/','url("./') for c in css]
(out/"wenkai.css").write_text(
 "/* 霞鹜文楷 GB Regular（OFL 1.1，见 public/fonts/lxgw-wenkai-gb/OFL.txt）\n"
 "   子集：0=站内现用字，1-4=GB2312 一级常用字其余部分；新文章出现子集外字时回退系统楷体/宋体，\n"
 "   需重跑子集脚本扩充（方法见 DEPLOY-LOG 2027-01-02 条目）。 */\n"+"\n".join(css)+"\n")
print("css bytes",os.path.getsize(out/"wenkai.css"))
