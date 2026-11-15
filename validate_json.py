import json
import os

files = ['go_handbook.json', 'linux_handbook.json', 'go.json', 'linux.json']
base_dir = os.path.join('app', 'src', 'main', 'assets', 'handbook')

for fname in files:
    fpath = os.path.join(base_dir, fname)
    with open(fpath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(f"=== Validating {fname} ===")
    if 'parts' in data:
        part_ids, ch_ids, sec_ids, blk_ids = set(), set(), set(), set()
        p_count, c_count, s_count, b_count = 0, 0, 0, 0
        for p in data['parts']:
            pid = p['id']
            assert pid not in part_ids, f"Duplicate part ID: {pid}"
            part_ids.add(pid)
            p_count += 1
            for c in p['chapters']:
                cid = c['id']
                assert cid not in ch_ids, f"Duplicate chapter ID: {cid}"
                ch_ids.add(cid)
                c_count += 1
                for s in c['sections']:
                    sid = s['id']
                    assert sid not in sec_ids, f"Duplicate section ID: {sid}"
                    sec_ids.add(sid)
                    s_count += 1
                    for b in s['blocks']:
                        bid = b['id']
                        assert bid not in blk_ids, f"Duplicate block ID: {bid}"
                        blk_ids.add(bid)
                        b_count += 1
        print(f"  Handbook OK | Version: {data['version']} | Parts: {p_count}, Chapters: {c_count}, Sections: {s_count}, Blocks: {b_count}")
    elif 'concepts' in data:
        c_ids = set()
        for c in data['concepts']:
            cid = c['id']
            assert cid not in c_ids, f"Duplicate concept ID: {cid}"
            c_ids.add(cid)
        print(f"  Concept Pack OK | Version: {data['version']} | Concepts: {len(data['concepts'])}")
