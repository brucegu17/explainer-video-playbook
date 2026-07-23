#!/usr/bin/env python3
"""整句字幕组生成器（硬性规范 §1）。

读 <project>/audio_meta.json（voices[].frame/duration_s/words，帧内相对时间），
按标点把词切成整句组（绝对时间），写回：
  1. <project>/caption_groups.json
  2. <project>/compositions/captions.html 里的 `var GROUPS = [...]` 行（若存在）

每组 words 只放一个整句 span（多 span 会被词间距样式拆开）。
用法：python3 make_caption_groups.py --project <dir> [--dry-run]
"""
import argparse, json, re, sys, os

PUNCT = set('，。？！；：、…—·,.?!;:')

def is_punct(tok): return all(c in PUNCT for c in tok)
def is_ascii(tok): return all(ord(c) < 128 for c in tok)

def join_tokens(toks):
    text = ''
    for i, t in enumerate(toks):
        if i > 0 and is_ascii(toks[i-1]) and is_ascii(t) and (len(toks[i-1]) > 1 or len(t) > 1):
            text += ' '   # "npm run" 加空格；"2"+"8"→"28"、"A"+"I"→"AI" 连写
        text += t
    return text

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', default='.')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    P = a.project

    meta = json.load(open(os.path.join(P, 'audio_meta.json')))
    starts, t = {}, 0.0
    for v in meta['voices']:
        starts[v['frame']] = t
        t += v['duration_s']
    total = round(t, 3)

    groups = []
    for v in meta['voices']:
        off, clause = starts[v['frame']], []
        def flush():
            nonlocal clause
            if not clause: return
            text = join_tokens([w['text'] for w in clause])
            s = round(off + clause[0]['start'], 3)
            e = round(off + clause[-1]['end'], 3)
            n = len(groups)
            groups.append({"id": f"caption-group-{n}", "frame": v['frame'],
                           "start": s, "end": e, "text": text,
                           "words": [{"id": f"caption-word-{n}-0", "text": text,
                                      "start": s, "end": e}]})
            clause = []
        for w in v['words']:
            flush() if is_punct(w['text']) else clause.append(w)
        flush()

    # 前置核查输出（合成前肉眼过一遍）
    for g in groups:
        flag = '  <-- 疑似碎片!' if len(g['text']) <= 1 else ''
        print(f"[{g['start']:7.2f}-{g['end']:7.2f}] f{g['frame']}  {g['text']}{flag}")
    print(f"共 {len(groups)} 组，总长 {total}s")
    if a.dry_run: return

    out = {"total_duration_s": total, "width": 1920, "height": 1080, "groups": groups}
    json.dump(out, open(os.path.join(P, 'caption_groups.json'), 'w'),
              ensure_ascii=False, indent=1)

    cap = os.path.join(P, 'compositions', 'captions.html')
    if os.path.exists(cap):
        src = open(cap).read()
        line = '  var GROUPS = ' + json.dumps(groups, ensure_ascii=False,
                                              separators=(',', ':')) + ';'
        src2, n = re.subn(r'^\s*var GROUPS = .*?;$', lambda m: line, src,
                          count=1, flags=re.M)
        if n != 1:
            sys.exit('captions.html 里没找到 var GROUPS 行，未修改')
        open(cap, 'w').write(src2)
        print('captions.html GROUPS 已更新')

if __name__ == '__main__':
    main()
