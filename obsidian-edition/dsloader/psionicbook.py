"""Nine psionic powers by the Complete Psionics Handbook, in both games' programs (Daaki's choice, 2026-12-30):
Synaptic Static, Energy Containment, Mind Bar, Control Body, Life Draining, Graft Weapon, Inertial Barrier here;
Project Force's save and Energy Containment's ten rounds are record patches (gamepatch, ravager.SPELL_FIXES), and
Ballistic Attack's roll to hit DSCLOG's (th_missiles). What each does, and where: the sources, dos/psionic_*.asm and
dos/rav_psionic_*.asm, which these bytes are built from (test_psionic_book.py builds them again). Some take the
place of the NOPs, or more, of a patch in gamepatch's or ravager's own table: laid_over makes one patch of the two.
"""

from typing import Iterable, Tuple

from .gamepatch import Patch


def laid_over(patches: Iterable[Patch], more: Iterable[Patch]) -> Tuple[Patch, ...]:
    """PATCHES and MORE as one table with no two patches over the same bytes: a patch of MORE that covers some of
    another's (its `original` those bytes as patched) is one with it, under the other's name."""
    out = list(patches)
    for new in more:
        end = new.offset + len(new.original)
        under = [p for p in out if p.offset < end and new.offset < p.offset + len(p.original)]
        if not under:
            out.append(new)
            continue
        start = min(new.offset, *(p.offset for p in under))
        size = max(end, *(p.offset + len(p.original) for p in under)) - start
        before, after = bytearray(size), bytearray(size)
        for p in (new, *under):  # (the game's bytes: NEW's where no other patch is)
            before[p.offset - start:p.offset - start + len(p.original)] = p.original
        for p in (*under, new):
            after[p.offset - start:p.offset - start + len(p.original)] = p.replacement
        out[out.index(under[0])] = Patch(under[0].name, start, bytes(before), bytes(after))
        for p in under[1:]:
            out.remove(p)
    return tuple(out)


SL = (
    # dos/psionic_static.asm
    Patch("psi_static", 0x5D5D8, bytes.fromhex(
        "6a03ff76fc9a5700080583c404ba08048ec2268a160001c1e208c1fa0b508ac2985a03d0526a20ff76fc0ee8"
        "e1f383c404b4005a03d04a8956fa8bdfc1e303b808048ec0268a870000250700b40050569a5700080583c404"
        "57560ee8b1f383c40457560ee8a8f383c404b4008946f8"),
        bytes.fromhex(
        "e8e7008946f856bb08058b76fcbb080457bf2000e895008946fa6bde205f6b7606208b879d668b979f662b84"
        "9d662b949f665e6698660fafc0660fbfd29090bb0804660fafd26601d066c1e8089090909090bb08053dcc11"
        "77503de1007610836efa023d7e057607836efa03909090")),
    Patch("psi_score", 0x5D682, bytes.fromhex(
        "8bdfc1e303b808048ec0268a870000250700b40050569a5700080583c40402460a8bdfc1e303ba08048ec226"
        "8a970000c1e208c1fa0b02c25057560ee826f383c4045a02d0feca8856fe"),
        bytes.fromhex(
        "eb366bdf08b808048ec0268a07985083e007505690909a5700080559595ac1fa0301d0509090bb080457560e"
        "e836f383c4045a00d04898c3e805008846feeb0ae8bfff02460a98c39090")),
    # dos/psionic_powers.asm
    Patch("psi_energy_saved", 0x78DD0, bytes.fromhex(
        "740a66c746fa00000000eb5666b901000000668b46fa66d3e8668946faeb43"),
        bytes.fromhex(
        "7512f646f22074118b460ca979fd7509a8867405668366fa0066d16efaeb43")),
    Patch("psi_damage_short", 0x78E55, bytes.fromhex(
        "c45e0e26890766260fb7076650668b46fa665a660fafc266bb640000006633d266f7f38b5e0e26890726833f"
        "007614"),
        bytes.fromhex(
        "f766fabb6400f7f3c45e0e26890709c07431eb1b8b460aba5802817e0c9200750d50560ee8a12d595909d2e9"
        "cf33c3")),
    Patch("psi_picture_short", 0x78E98, bytes.fromhex(
        "8bdec1e305b8b0038ec02683bf4400ff74118bdec1e3058ec0268b8744008946deeb548bdec1e305b8b0038e"
        "c02680bf4700ff743d8bdec1e3058ec0268a874700986bc012baa8038bd88ec22683bf0300ff741e8bdec1e3"
        "05b8b0038ec0268a874700986bc0128bd88ec2268b870300ebacc746deffff"),
        bytes.fromhex(
        "89f3c1e305b8b0038ec0268b474483f8ff751e268a47479883f8ff74146bd8129090909090909090b8a8038e"
        "c0268b47038946deeb415357268b1fc1e305c1e7058b879d66baa8038b979f662b859d662b959f6666985f5b"
        "903db003660fafc0660fbfd2660fafd26601d0663d110500000f83782dc390")),
    Patch("psi_drained", 0x79472, bytes.fromhex(
        "9090909090909090909090909090909090"),
        bytes.fromhex(
        "eb0f39d07e06b90400e9380e31c9c39090")),
    Patch("psi_drain_adds", 0x796C1, bytes.fromhex(
        "804eeb04"),
        bytes.fromhex(
        "0846eb90")),
    Patch("psi_energy_save", 0x79B6A, bytes.fromhex(
        "f746e0860074088a46fecdf08846fe"),
        bytes.fromhex(
        "f646e0867409f646f4207403d066fe")),
    Patch("psi_barrier_call", 0x79D30, bytes.fromhex(
        "0bf67d0233f68bc6"),
        bytes.fromhex(
        "e80d029090909090")),
    Patch("psi_barrier", 0x79F40, bytes.fromhex(
        "9090909090909090909090909090909090909090909090909090909090909090909090909090"),
        bytes.fromhex(
        "09f67f0531f689f0c3f646127b74f78b5e0036807f1400750a8b46144074e73c8d74e3e96b1d")),
    Patch("psi_missile_effect", 0x7A0CA, bytes.fromhex(
        "c45e0a26f64703107409"),
        bytes.fromhex(
        "b21ce8f401750c909090")),
    Patch("psi_breath_effect", 0x7A14D, bytes.fromhex(
        "c45e0a26f64703107403"),
        bytes.fromhex(
        "b21ce871017506909090")),
    Patch("psi_mb_jump", 0x7A25D, bytes.fromhex(
        "11"),
        bytes.fromhex(
        "13")),
    Patch("psi_mind_bar_powers", 0x7A26F, bytes.fromhex(
        "56900ee8eb0e590bc0740dc45e0826f64703087403e969ff"),
        bytes.fromhex(
        "eb168d8462ff83f802730dc45e0826f647040175da909090")),
    Patch("psi_no_spell", 0x7A29C, bytes.fromhex(
        "12"),
        bytes.fromhex(
        "3d")),
    Patch("psi_find", 0x7A2A5, bytes.fromhex(
        "8ec0268a87490098eb0233c03d22007503e937ff83feff74128bdec1e305b8b0038ec0268a87490098eb0233"
        "c03d2f007503e916ff"),
        bytes.fromhex(
        "8ec0268a47493c2274043c2f7527e93affba100ec3909090909090909090b890038ec08b0e241e41bbfc0083"
        "c30ae201c3e9b92190")),
    Patch("psi_mind_bar_chance", 0x7A4EE, bytes.fromhex(
        "56900ee82c0c590bc07604"),
        bytes.fromhex(
        "eb1cc746f44c00eb069090")),
    Patch("psi_mind_bar", 0x7A50A, bytes.fromhex(
        "909090909090909090909090909090909090909090909090909090909090"),
        bytes.fromhex(
        "eb1c560ee80f0c5909c075e38d8462ff83f80272d1ebdc90909090909090")),
    Patch("psi_energy_half", 0x7B580, bytes.fromhex(
        "8bc6992bc28bf0d1fe8b460ca979fd750b85c0740726f64704207519"),
        bytes.fromhex(
        "d1feeb05d1feeb2f908b460ca979fd750ba886740726f647042075e8")),
    Patch("psi_heal", 0x7BC1D, bytes.fromhex(
        "558bec568b4e068b76088bd96bdb03b860038ec0268b87370c6bc03ac41e651603d8268b47046bc047c41e61"
        "1603d8268b47088bd96bdb03ba60038ec2268b97370c6bd23ac41e651603da262b073bc67e048bc6eb448bd9"
        "6bdb03b860038ec0268b87370c6bc03ac41e651603d8268b47046bc047c41e611603d8268b47088bd96bdb03"
        "ba60038ec2268b97370c6bd23ac41e651603da262b078bf00bf67e1b8bd96bdb03b860038ec0268b87370c6b"
        "c03ac41e651603d826013751900ee8ef04595e5dcb"),
        bytes.fromhex(
        "5589e5566b5e06038b760890909090b860038ec0266b87370c3ac41e651601c3266b4704470653c41e611601"
        "c3268b47085b07262b079090ba60035039f07e0289f009c07f0231c026010729c6ff76060ee85c05595a89f0"
        "5e5dcbb890038ec08b0e241e41bbfc0083c30ae201c326807f048f75f3e939d2576a0036ff771cff76149a70"
        "00980559eb1e6a00368b1f368b1f36ff77f036ff77f29090909090909090909a6b00e00483c40629c6790231"
        "f689f0c3e8a4ff73f88b5e0036807f140075c7ebb3")),
    Patch("psi_drain", 0x7BD28, bytes.fromhex(
        "8a460a506668580200006a45ff760c5656"),
        bytes.fromhex(
        "e83ed1517413506a00526a45ff760c5656")),
    Patch("psi_drain_up", 0x7BD41, bytes.fromhex(
        "56900ee88604595e5dcb"),
        bytes.fromhex(
        "560ee8870459585e5dcb")),
    Patch("psi_graft_jump", 0x7C23A, bytes.fromhex(
        "2b"),
        bytes.fromhex(
        "0e")),
    Patch("psi_graft", 0x7C249, bytes.fromhex(
        "9090909090909090909090909090909090909090909090909090909090"),
        bytes.fromhex(
        "f646fc02741746eb147e0231d2f7da01d083f80a7e02b00ae910d29090")),
    Patch("psi_to_hit", 0x7C439, bytes.fromhex(
        "6a49579abb00980583c4048bd08bda6bdb0ab890038ec02639bf060175573b16241e7d518bda6bdb0ab89003"
        "8ec0268b9f08016bdb03b860038ec0268b87370c8946fe8bdf6bdb03b860038ec0268b87370c6bc03ac41e65"
        "1603d8268a471d8b56fe6bd23a8b1e651603da263a471d750346eb014e"),
        bytes.fromhex(
        "b249e885deb960037538266b5f02038ec190b89003266b87370c3a6bdf03266b9f370c3ac416651690b96003"
        "01d301d0268a4f1d9390b86003263a4f1d74024e4e46b20ae843de90b96003750a26807f048e750383ee06eb"
        "1c26807f048f740c26393f7507263857067501c3e928de909090909090")),
)

WAKE = (
    # dos/rav_psionic_static.asm
    Patch("psi_static", 0x61D6B, bytes.fromhex(
        "6a03ff76fc9aa004980083c404bad0038ec2268a164008c1e208c1fa0b508ac2985a03d0526a20ff76fc0ee8"
        "daf783c404b4005a03d04a8956fa8bdf6bdb03b8d0038ec0268a87e007250700b40050569aa004980083c404"
        "57560ee8aaf783c40457560ee8a1f783c404b4008946f8"),
        bytes.fromhex(
        "e8e7008946f856bb98008b76fcbbd00357bf2000e895008946fa6bde255f6b7606258b87c5678b97c7672b84"
        "c5672b94c7675e6698660fafc0660fbfd29090bbd003660fafd26601d066c1e8089090909090bb98003dcc11"
        "77503de1007610836efa023d7e057607836efa03909090")),
    Patch("psi_score", 0x61E15, bytes.fromhex(
        "8bdf6bdb03b8d0038ec0268a87e007250700b40050569aa004980083c40402460a8bdf6bdb03bad0038ec226"
        "8a97e007c1e208c1fa0b02c25057560ee81ff783c4045a02d0feca8856fe"),
        bytes.fromhex(
        "eb366bdf03b8d0038ec0268a87e007985083e00750569aa004980059595ac1fa0301d0509090bbd00357560e"
        "e82ff783c4045a00d04898c3e805008846feeb0ae8bfff02460a98c39090")),
    # dos/rav_psionic_cast.asm
    Patch("psi_energy_saved", 0x651DF, bytes.fromhex(
        "740a66c746fa00000000eb3766b901000000668b46fa66d3e8668946faeb24"),
        bytes.fromhex(
        "7512f646e90474118b460ca979fd7509a8867405668366fa0066d16efaeb24")),
    Patch("psi_drain_adds", 0x665FD, bytes.fromhex(
        "804eed04"),
        bytes.fromhex(
        "0846ed90")),
    Patch("psi_energy_save", 0x66E59, bytes.fromhex(
        "f746f4860074088a46fe90908846fe"),
        bytes.fromhex(
        "f646f4867409f646ed047403d066fe")),
    # dos/rav_psionic_powers.asm
    Patch("psi_barrier_call", 0x835FA, bytes.fromhex(
        "0bf67d0233f68bc6"),
        bytes.fromhex(
        "e85e0489f0909090")),
    Patch("psi_barrier", 0x83A59, bytes.fromhex(
        "909090909090909090909090909090909090909090909090909090909090909090909090909090"),
        bytes.fromhex(
        "eb2509f67f0331f6c3f646127b74f98b5e0036807f1400750a8b46144074e93cee74e5e99e2890")),
    Patch("psi_missile_effect", 0x8436B, bytes.fromhex(
        "c45e0a26f64705807412"),
        bytes.fromhex(
        "b22fe8121e7515909090")),
    Patch("psi_breath_effect", 0x84452, bytes.fromhex(
        "c45e0a26f64705807403"),
        bytes.fromhex(
        "b22fe82b1d7506909090")),
    Patch("psi_mb_jump", 0x846B5, bytes.fromhex(
        "68"),
        bytes.fromhex(
        "7a")),
    Patch("psi_mind_bar_powers", 0x84721, bytes.fromhex(
        "26f6470601750726f6470502744283feff7412569a0300b800598bd88ec2268a471998eb0233c03d45007503"
        "e912fe83feff7412569a0300b800598bd88ec2268a471998eb0233c03d5b007503e9f1fd"),
        bytes.fromhex(
        "26f747050201744883feff7443eb04e9100490569a0300b8005989c38ec2268a47193c4574063c5b7402eb24"
        "e912feff76145657909a7a00980583c40608c075ebebba75b826f647080175e3ebaf9090")),
    Patch("psi_mind_bar_chance", 0x84AFC, bytes.fromhex(
        "f646f6017422"),
        bytes.fromhex(
        "f646f601eb31")),
    Patch("psi_mind_bar", 0x84B31, bytes.fromhex(
        "909090909090909090909090909090909090909090909090909090909090"),
        bytes.fromhex(
        "eb1c74ef8d8401ffd1e875c5408946feebdd8d8401ffd1e8c45e08e915fc")),
    Patch("psi_energy_half", 0x85189, bytes.fromhex(
        "8bc6992bc28bf0d1fe8b460ca979fd750b85c0740726f64709047519"),
        bytes.fromhex(
        "d1feeb05d1feeb2f908b460ca979fd750ba886740726f647090475e8")),
    # (its Prayer asks 834BEh for the sides: ravager.py's prayer_side)
    Patch("psi_to_hit", 0x85A86, bytes.fromhex(
        "756a48579a6100d80083c4048bd08bda6bdb0ab870038ec02639bf4d0275573b1600217d518bda6bdb0ab870"
        "038ec0268b9f4f026bdb03b888038ec0268b87340c8946fe8bdf6bdb03b888038ec0268b87340c6bc031c41e"
        "c91903d8268a47158b56fe6bd2318b1ec91903da263a4715750346eb014e"),
        bytes.fromhex(
        "42b248e8f606b98803753826ff770289fb9090b87003e81fda88c15be819da38c874024e4e46eb1b9090b970"
        "0390909090909090909090b88803909090909090909090b214e8b40690b98803750b26817f04ef00750383ee"
        "06eb1b909090909090909090909090909090909090909090909090909090")),
    Patch("psi_heal", 0x86105, bytes.fromhex(
        "558bec568b4e068b76088bd96bdb03b888038ec0268b87340c6bc031c41ec91903d826807f14077203e90c01"
        "8bd96bdb03b888038ec0268b87340c6bc031c41ec91903d8268b47046bc048c41ec51903d8268b47088bd96b"
        "db03ba88038ec2268b97340c6bd231c41ec91903da262b073bc67e048bc6eb448bd96bdb03b888038ec0268b"
        "87340c6bc031c41ec91903d8268b47046bc048c41ec51903d8268b47088bd96bdb03ba88038ec2268b97340c"
        "6bd231c41ec91903da262b078bf00bf67e1b8bd96bdb03b888038ec0268b87340c6bc031c41ec91903d82601"
        "378bd96bdb03b888038ec0268b87340c6bc031c41ec91903d826807f1402741f8bd96bdb03b888038ec0268b"
        "87340c6bc031c41ec91903d826807f1403751d8bd96bdb03b888038ec0268b87340c6bc031c41ec91903d826"
        "c6471401"),
        bytes.fromhex(
        "5589e5566b5e06038b760890909090b888038ec0266b87340c31c41ec91901c35626807f1407734858266b47"
        "0448069090ba880353c41ec51901c3268b47085b07262b075039f07e0289f009c07f0231c026010790909090"
        "9090ba880329c6268a47143c0274043c03750526c64714015a89f05e5dcb90909090909090b870038ec08b0e"
        "002141bb430283c30ae201c326817f04f00074f226393f75ed2638570675e7c39090b870038ec08b0e002141"
        "bb430283c30ae201c326817f04f00075f25357266b1f25ba88036bff258b87c5678b97c7672b85c567669866"
        "0fafc0909090bb88032b95c767660fbfd2660fafd26601d0663d1105000090909090909090bb88035f5b73ab"
        "8b5e00c339d07e07b90400ba100ec331c9c3909090909090bb880309d27e0231d2f7da01d083f80a7e02b00a"
        "ebd69090")),
    Patch("psi_drain", 0x862DB, bytes.fromhex(
        "8a460a506668580200006a22ff760c5656"),
        bytes.fromhex(
        "e81501517413506a00526a22ff760c5656")),
    Patch("psi_drain_up", 0x862F4, bytes.fromhex(
        "8bde6bdb03b888038ec0268b87340c6bc031c41ec91903d826807f1402741f8bde6bdb03b888038ec0268b87"
        "340c6bc031c41ec91903d826807f1403751d8bde6bdb03b888038ec0268b87340c6bc031c41ec91903d826c6"
        "4714015e5dcb"),
        bytes.fromhex(
        "5690909090b888030ee805fe83c4045e5dcb6a00368b1f368b1f36ff77ee36ff77f09a66006805eb1ee88bfe"
        "732236807f140075dd576a0036ff771cff761490909a700008065983c40629c6790231f6c350560ee8bafd59"
        "59e9d8fe9090")),
    Patch("psi_graft_jump", 0x863DB, bytes.fromhex(
        "2b"),
        bytes.fromhex(
        "0e")),
    Patch("psi_graft", 0x863EA, bytes.fromhex(
        "9090909090909090909090909090909090909090909090909090909090"),
        bytes.fromhex(
        "f646fd04741746eb148b460aba580231c9817e0cf3000f8441ffc39090")),
)
