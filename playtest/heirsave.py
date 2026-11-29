# heirsave.py IN.SAV OUT.SAV OBJ...: a copy of a Shattered Lands save whose party's items, first to last (member 0's
# lists first), are given object OBJ's own item record in turn (the Loader's copy of SEGOBJEX.GFF's, so its own items
# too: Hayneedle 2590), each keeping its links (+4, +8) and slot (+11h): a party carrying heirlooms for a transfer test
# (an OBJ of rec=HEX gives that whole record: a Loader item with no RDFF of its own, `worldgear.bracers(5).hex()`)
# (`python -m dsloader.ravtransfer OUT.SAV RAVFOLDER $WORK/inst dos`; logs/2026-11-29-magic-glows.md).
import os, struct, sys, tempfile
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader import dataitems, gff, icons, ravtransfer as rt
GAME = os.environ.get('DS_GAME', os.path.join(os.environ.get('PLAYTEST_WORK', '/tmp/playtest'), 'inst'))
data = open(sys.argv[1], 'rb').read(); save = gff.read_gff(data)
copy = os.path.join(tempfile.mkdtemp(prefix='heir-'), icons.OBJECTS_FILE)
icons.write_objects(os.path.join(GAME, icons.OBJECTS_FILE), copy)
sl = gff.read_gff(open(copy, 'rb').read())
creatures, items, lists = (bytearray(save[('SAVE', n)]) for n in (rt.CREATURES, rt.ITEMS, rt.LISTS))
nums = []
for m in range(4):
    rec = creatures[m * rt.SL_CREATURE:(m + 1) * rt.SL_CREATURE]
    for at, _ in rt.SL_LISTS:
        lst = struct.unpack_from('<H', rec, at)[0]
        if lst == rt.NONE or (lst + 1) * 3 > len(lists):
            continue
        n = struct.unpack_from('<H', lists, lst * 3 + 1)[0]
        while n != rt.NONE:
            nums.append((m, n))
            n = struct.unpack_from('<H', items, n * rt.SL_ITEM + rt.ITEM_NEXT)[0]
for (m, n), obj in zip(nums, sys.argv[3:]):
    new = bytearray(bytes.fromhex(obj[4:]) if obj.startswith('rec=') else
                    dataitems.records(sl[('RDFF', int(obj))])[0][0].data[:rt.SL_ITEM])[:rt.SL_ITEM]
    old = items[n * rt.SL_ITEM:(n + 1) * rt.SL_ITEM]
    for a, size in ((4, 2), (8, 2), (0x11, 1)):
        new[a:a + size] = old[a:a + size]
    items[n * rt.SL_ITEM:(n + 1) * rt.SL_ITEM] = new
    print('member', m, 'item', n, '->', obj)
open(sys.argv[2], 'wb').write(icons.with_chunks(data, {('SAVE', rt.ITEMS): bytes(items)}))
