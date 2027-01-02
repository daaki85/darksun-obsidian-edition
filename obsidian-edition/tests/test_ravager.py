"""Wake of the Ravager's side of the Loader (dsloader.ravager): its patch table, its spell records'
fixes, the config that starts it, and the launch's choice of game. With DSUN_WOTR naming the
player's own Wake of the Ravager folder (never in the repository), the copy is made from its files."""
import os
import re
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import art, bookmoves, computercontrol, dataitems, game, gamepatch, gff, housegazit, icons, idle, itemprices, launch, menuwindow, npcitems, npckits, oldclass, picturelimit, psionicbook, ravager, ravarrows, ravicons, ravitems, ravobjects, ravportraits, ravscripts, ravspells, sequelicons  # noqa: E402

WOTR = os.environ.get("DSUN_WOTR")


def helper_parts(exe):
    """DSCLOG2.EXE's image (past its 32-byte EXE header), its header's place there, and where its tail and
    its install are in the image (the header's +1836, TAIL_PARAS; the EXE header's CS, INSTALL_PARAS)."""
    image = exe[32:]
    hdr = image.find(b"DSCLOGR1")
    return image, hdr, struct.unpack_from("<H", image, hdr + 1836)[0] * 16, struct.unpack_from("<H", exe, 0x16)[0] * 16


def helper_vectors(exe):
    """The interrupts DSCLOG2 hooks: ALL_VECTORS (the header's +144, in the install), a byte each."""
    image, hdr, _, install = helper_parts(exe)
    table = install + struct.unpack_from("<H", image, hdr + 144)[0]
    return {image[at] for at in range(table, len(image), 3)}


def recompiled():
    """A start of Dark Sun Recompiled, which has all there is: in DOSBox the figures that move while they stand are
    left out (idle.held)."""
    from unittest.mock import patch
    return patch.object(launch, "RECOMPILED_NOW", "dsun")


class TableTests(unittest.TestCase):
    def test_yuan_ti_only_pay_once(self):
        from dsloader import gpl, scriptfixes
        # Both callers enter the same distance tests. Only reaching the award may mark it paid.
        first = bytes.fromhex("18e28c8089279101b1e1d90384")
        code = bytes(0x6c2) + first
        code = code.ljust(0x758, b"1") + bytes.fromhex("4f00628602")
        out = scriptfixes.repaired(245, code, ravscripts.SCRIPT_DETOURS)

        def target(at):
            self.assertEqual(out[at], scriptfixes.JUMP)
            return int.from_bytes(out[at+1:at+3], "big")

        entry = target(0x6c2)
        flag = ravscripts.TEMPLE_PAID
        test = gpl.encode_op((24, [("expr", [("var", 135, flag), "==", ("n", 1)])]))
        self.assertTrue(out.startswith(test + bytes([scriptfixes.IF]), entry))
        skip = entry + len(test) + 1
        self.assertEqual(out[skip+2], scriptfixes.RETURN)  # (the caller goes on)
        self.assertTrue(out.startswith(bytes([scriptfixes.ENDIF]) + first, int.from_bytes(out[skip:skip+2], "big")))
        mark = gpl.encode_op((22, [("n", 1), ("var", 7, flag)]))
        self.assertTrue(out.startswith(mark, target(0x758) + len(ravscripts._YUAN_TI)))

    def test_stock_hover_jumps_skip_both_lantern_pointer_pushes(self):
        for patches in (gamepatch.PATCHES, ravager.PATCHES):
            hover = next(p for p in patches if p.name == "light_hover_name")
            self.assertEqual(hover.original[-1:], b"\x90")
            self.assertEqual(hover.replacement[-2:], b"\x06\x50")
            jumps = [p for p in patches if p.name.startswith("light_hover_jump_")]
            self.assertEqual(len(jumps), 4)
            for jump in jumps:
                for code, target in [(jump.original, hover.offset + 4),
                                     (jump.replacement, hover.offset + 5)]:
                    self.assertEqual(code[0], 0xEB)
                    self.assertEqual(jump.offset + 2 + int.from_bytes(code[1:], "little", signed=True), target)
                self.assertIn(jump.name, gamepatch.LANTERN_PATCHES)

    def test_patches_reuse_sl_bytes_but_their_own(self):
        """A patch named after one of Shattered Lands' has its bytes, at the sequel's offset; only the
        path (the sequel's DS address), rand() (its seed's address), the saving throw's compare (its
        branch the other way), the AC function's end (rewritten), the least scores (the sequel's sheet and table) and Share Strength's loop (its effect
        records' fields and live count elsewhere) differ; the sequel's own patches (none of SL's name) count
        as differing."""
        sl = {p.name: p for p in gamepatch.PATCHES}
        own = set()
        for p in ravager.PATCHES:
            if p.name not in sl or (p.original, p.replacement) != (sl[p.name].original, sl[p.name].replacement):
                own.add(p.name)
        self.assertEqual(own - {p.name for p in idle.patches(True) + oldclass.patches(True) + computercontrol.patches(True)}, {"dual_spells", "view_dam_plus", "list_card_draw", "list_card_open", "list_card_read", "list_card_row", "turn_info_ask", "turn_info_pass", "turn_info_icon", "shape_over", "shape_leave", "shape_hit_use", "shape_hit_bar", "shape_item", "shape_put", "shape_kreen", "shape_poison", "pp_turn", "shape_blast", "mastyrial_class", "resist_class_magic", "resist_class_16",  # (DSCLOG2's own site number)
                               "purchase_refused", "prayer_side", "prayer_side_save", "strength_of_one_sheet", "strength_of_one_read", "strength_of_one_take", "fight_member_record", "hold_ends", "script_save_sign", "spell_key_c", "animation_key_a",
                               "sunray_saved", "magma_golem_fire", "target_sides", "target_picked", "target_entranced", "target_sanctuary", "target_level",
                               "target_saves", "plan_of_thing", "free_strength", "tarr_locals", "tarr_facing", "tarr_turns", "scene_wait", "tarr_pictures", "tarr_pictures2", "tarr_pictures3", "tank_pictures", "blow_shell", "spell_no_caster", "spikes_slow", "item_moves", "spike_growth_full", "save_list_ten",
                               "suffocating_ends", "cr_thac0_clean", "discipline_own", "discipline_first", "discipline_down", "area_holds_ask", "area_holds_kind_2", "area_holds_which", "area_holds_kind_3", "area_holds_fight", "area_holds_done", "area_holds_state", "web_time", "web_time_entry", "power_on_self", "power_on_self_far", *({p.name for p in psionicbook.WAKE} & {p.name for p in ravager.PATCHES} - {"psi_graft_jump"}), "charm_kept", "charm_asked", "charm_noted", "charmed_defeat", "fight_in_cloud_from", "weapon_cast_mark", "weapon_cast_script", "undead_hurt", "undead_only", "dust_case", "dust_ends", "script_harm_kept", "save_always_closed", "save_needs_room", "body_used", "bodies_kept", "one_reply_keys", "spell_words_frame", "spell_words_stay", "reply_numbers", "reply_number_keys", "look_box_keys", "look_box_hears", "field_escape", "field_escape_key", "field_escape_on", "defeat_keys", "swap_place", "roster_scroll", "reply_kept", "status_feeble", "status_feeble_word", "trip", "fire_ring", "use_sign_own_plus", "timed_events_full", "spell_queue_full", "fight_over_charmed", "end_move_waits", "script_item_page", "rift_target", "rift_target_on", "rift_hp", "summon_four_6", "summon_five_1_3", "summon_five_8", "summon_five_9", "main_hand_first", "free_look_wait", "free_look_view", "light_empty_frame", "light_hover_name", "light_bind", "light_hover_next",
                               "light_hover_clear_next", "light_drag_own", "light_accept", "light_class",
                               "light_owner_list", "light_owner_check", "light_wear_effect", "light_remove_effect",
                               "light_swap_effect", "light_clear", "light_load", "light_draw", "light_draw_next",
                               "dead_leave", "dead_listed", "area_struck", *(f"attack_over_{at:x}" for at in (0x5C0E9, 0x20F9C, 0x239DE, 0x24266)),
                               "path", "slots_tenth", "winds_every_element", "save_signed", "rand", "race_save", "race_poison", "remove_curse_ends_curse_rav", "dispel_skips_curse_count_rav", "dispel_skips_curse_jump_rav", "dispel_skips_curse_key_rav", "bless_keeps_curse_rav", "ac", "save_natural", "save_sum", "save_nat",
                               "ammo_cap", "least_scores", "ammo_turn", "aoo_test", "aoo_post", "aoo_kept", "aoo_round", "aoo_guard_mark", "aoo_shot", "ammo_okay_1", "ammo_okay_2", "ammo_okay_3",
                               *(f"new_okay_{at:x}" for at, _ in ravager.NEW_AS_OKAY), "power_end_live", "power_end_handle",
                               "power_end_owner", "power_end_count",  # (Share Strength's: the sequel's fields)
                               "pic_full", "pic_place", "pic_count", "pic_fail", "arrows_close", "arrows_lit_on", "arrows_lit_off", "stealth", "bless_from_cell", "ammo_power", "pile_laid", "pile_left", "order_target_x", "halfling_sling", "halfling_sling_types", "area_over_figures", "label_end", "menu_page_up", "menu_page_down", "menu_command", "menu_frame", "menu_click", "menu_key_esc", "menu_key_tab", "menu_map_button", "menu_map_test", "question_left", "menu_map_answer", "absorb_no_strength", "absorb_end", "rest_cures_first", "npp_save", "aid_hp_time", "aid_hp_time_end", "aid_hp_time_stunned", "aid_hp_time_cold", "aid_hp_time_out", "acid_rounds", "acid_burn", "acid_once", "acid_use", "acid_round", "ns_image", "ns_blow", "use", "window", "window_fail", "box_torch_value", "item_box", "view", "look", "inventory", "weapon", "spell_cast", "scroll", "tick", "panel_flip", "pointer", "centre", "follow_1", "follow_2", "follow_3", "camera_still", "party_spread", "party_gather", "formation_room", "formation_in", "formation_out", "pace_pass", "pace_draw",
                               *(f"night_pass_{n}" for n in range(6)),  # (DSCLOG2's own site number)
                               "cr_thac0_hp", "cr_thac0_hp2", "cr_thac0_psp", "cr_thac0_con", "flip_wait", "save_page", "save_click", "save_exit_answer", "save_exit_left", "save_exit_clear", "save_page_open", "load_down", "load_down_room", "title_leader", "dead_lead", "fallen_no_click", "guard_not_aiming", "wait_not_aiming", "lone_leader", "lone_leader_add", "load_pick", "greq_save", "greq_save_2", "hp_best", "helm_ac", "helm_ac_2", "box_ac", "held_hit", "held_damage", "two_weapons", "off_hand", "roll_max_hp",
                               "two_handed_other", "held_step_drawn", "two_handed_new", "heavy_other", "cahulaks_two", "cahulaks_swing",
                               "cahulaks_hit", "cahulaks_move", "nauseated_name", "save_penalty_name", "reach", "unseen_target", "second_foe_back", "no_double", "ranger_level", "enlarge_roll", "enlarge_dice", "scroll_learn", "learn_said", "learn_refused", "pick_any", "pick_list", "pick_page", "blur_save", "fire_shield_save", "stinking_cloud_round", "classless_save_level", "chaos_int", "color_spray_level", "cloudkill_save", "cloudkill_kills", "flame_arrow_count", "biofeedback_least", "cast_level_kept", "lower_resistance_manual", "strength_dice", "cell_adjustment_heal", "flesh_armor_roll", "flesh_armor_keep", "flesh_armor_level", "feeblemind_psionics", "rainbow_pattern_damage", "hold_undead_level", "turn_undead_manual", "spell_hit", "spell_hit_immune", "rest_hp", "rest_spells", "class_can_use", "kreen_race", "thief_skill_armour", "thief_skill_armour_out", "cast_armour", "cast_quick_icon", "cast_quick_icon_2", "cast_quick", "cast_use", "cast_use_asked", "cast_use_lit", "cast_use_lit_asked", "item_weapon", "item_skip", "item_armour", "mc_con", "mc_uncon", "rl_score", "rl_hp", "rl_roll_4", "cr_blank_open_disc", "cr_blank_race_disc", "cr_blank_cleric_sphere",
                               "cr_blank_ranger_sphere", "cr_blank_druid_sphere", "cr_blank_psi_disc", "cr_roll_any", "cr_roll_any_loop",
                               "keys_once", "cr_ready", "cr_ready_done", "cr_done_begun", "cr_done_clicks", "cr_done_over", "cr_done_board", "cr_done_ranger", "cr_blank_new_spells", "cr_new_alive", "cr_marked_first", "cr_marked_second", "psi_table", "cr_keep_sphere", "cr_keep_sphere_back", "rl_con", "rl_sum", "priest_thac0", "scholar_thac0", "adnd_slots", "regen_rate", "con_save", "dual_level_menu", "dual_level_view",
                            "kit_initiative", "kit_ranger_cast", "kp_disc_win", "kp_sphere_win", "kp_disc_click",
                            "kp_sphere_click", "kp_shown", "kp_class", "kp_race", "kp_open", "dual_kit", "dual_ban", "dual_sphere", "dual_gear", "dual_gear_member",
                            "el_sphere_know", "el_sphere_level", "el_sphere_cast",
                            "psionic_blast", "blast_knockout", "rl_try", "roll_store", "gear_done",
                            "price_shown", "price_afford", "price_buy", "sell_price", "sell_count", "stack_price_unit", "stack_price_line", "sell_keep",
                            "message_window", "message_shown", "message_delay", "text", "message", "mouse_init", "mouse_set", "speech_wait", "voice_wait", "narration_once_seg", "narration_once", "narration_once_push", "narration_once_stack", "fli_key", "fli_end",
                            "dual_level_window", "dual_old_prime", "dual_new_prime", "floor_all", "floor_rect", "protection_ac", "protection_save", "amulet_resistance", "weapon_cast", "weapon_bonus_cast", "worn_spell_off", "shot_facing", "split_no_room", "chest_kept", "two_class_level_bit", "two_class_level_shift", "protection_halves", "detonate_listed", "hit_spends_none", "held_scores", "ms_setup", "ms_spend", "devourer_class", "devourer_dice", "devourer_hit", "devourer_death", "water_of_life_lends", "energy_kinds", "join_ready", "tome", "book_use", "plain_arrow", "spec_damage", "dam_line", "spell_page_again", "spell_page_colours", "held_pointer", "pointer_kept", "missile_line", "view_dam", "ef_rows", "ef_click", "unlook", "hit", "ranger_two", "greq_load", "shop_loop",
                            "import_keeps_difficulty",
                            "heal_over_most", "lend_over_most", "lend_nothing",
                            "walk_goes_on", "follower_pace", "follower_next", "follower_after", "follower_squares", "follower_free", "follower_lift", "follower_test",
                            "follower_mark", "follower_mark_others", "gather_marks", "stray_line", "stray_line_mirrored", "far_search", "far_search_time", "no_way_ends",
                            "evil_radius_side", "word_stun_over", "word_stun_time", "shell_stands", "condition_weights", "bar_box_signed", "bar_most_signed", "bend_bars", "quiet_tunes",
                            "effects_click_low", "effects_click_high", "effects_click_spell", "effects_click_shell",
                            "greq_whole", "join_cut", "synth_one_record", "fight_track_step", "second_cd", "help_last_switch", "help_last_switch_back",
                            "sound_3c", "sound_3e", "sfx_volume_full", "sunstroke_saved", "sunstroke_held", "sheet_party_loop", "sheet_table", "sheet_record_size",
                            "sheet_record_load", "sheet_save_size", "sheet_new_tail", "thief_table", "backstab_dice",
                            "cr_picks", "psi_grant", "psi_grant_psionicist", "psi_count", "psi_list", "psi_cycle",
                            "psi_click", "pick_top", "level_cap_up", "level_cap_view", "level_clamp", "xp_suffix", "level_ordinal",
                            "thief_hd_roll", "thief_hd_con", "thief_hd_clamp", "save_table", "f10_pin",
                            "cr_weapons", "pk_win", "pk_title", "pk_fill", "pk_click", "pk_icon", "pk_hover", "gear_hands", "lv_weapons",
                            "fig_wide_all", "fig_wide", "fig_keep", "shop_shine",
                            "pp_show", "pp_click", "pp_lit", "pp_arm", "pp_text_hover", "pp_text_info", "pp_info",
                            "pp_hand", "pp_pointer", "shinobi_mage", "psp_use", "psp_can_use", "psp_failed", "psp_hover", "psp_defence", "psionic_defence", "psp_keep",
                            "psp_can_keep", "hit_die", "hit_gain", "max_psp", "hit_round", "kit_cast_level", "kit_cure", "avenger_cause_area",
                            "avenger_cause_one",
                            "cr_die", "shinobi_cast_level", "shinobi_level_up", "poison_hit", "arrow_plus",
                            "raise_dead_roll",  # (deathrules.py: Shattered Lands has no roll)
                            "lock_site", "shots_left", "roster_delete", "ac_limit_unset", "gladiator_armour", "ai_wall", "kreen_claws",
                            "berserk_add", "berserk_end", "kill_share", "kill_paid", "kill_living", "mislead_no_effect", "cannot_move_name", "raise_fails_spelling", "ef_charges", "ef_icon", "size_pre", "box_picture_item", "box_picture_object",
                            "inventory_figure", "inventory_figure_load", "foe_way", "regen_dead", "regen_signed", "psp_over_most", "prof_drain", "foe_corners", "foe_corners_count",
                            "creation_portrait", "creation_portrait_open", "small_figure"}
                         | {"sheet_stride_%x" % at for at in ravager.SHEET_STRIDES if at not in (0x8614D, 0x86199)}  # (the 48h sheet; two in psionicbook's heal)
                         | {"sheet4_%x" % f[0] for f in ravager.SHEET4_FIELDS}  # (the summoned ally's sheet)
                         | {"xp_need_%x" % at for at in ravager.XP_READS}  # (DSCLOG2's own interrupts)
                         | {"item_name_%x" % at for at in ravager.NAME_READS}
                         | {p.name for p in ravspells.program_patches()}  # (the new spells)
                         | {p.name for p in ravager.PATCHES if p.name.startswith("own_spells_")}  # (site 188)
                         | {p.name for p in ravager.PATCHES if p.name.startswith(("prismatic_", "petrified_"))}
                         | {p.name for p in ravager.PATCHES
                            if p.name.startswith(("fight_apart", "party_apart", "member_apart", "map_button_",
                                                  "power_words_"))}
                         | {p.name for p in ravager.PATCHES if p.name.startswith(("friend_or_foe", "stench_"))}  # (summoned creatures, Channel Stench)
                         | ravportraits.PATCH_NAMES  # (the talk portraits at Shattered Lands' size)
                         | {p.name for p in ravager.RESTART_PATCHES})  # (the game menu's RESTART)
        self.assertEqual(len({p.name for p in ravager.PATCHES}), len(ravager.PATCHES))

    def test_gear_hands(self):
        """A new character's starting gear (the table of GEAR_TABLE_AT) puts every weapon in the right hand
        (3) and every shield in the left (10): the fighter's long sword and the cleric's club in front of their
        shields, the druid's, preserver's and psionicist's weapon out of the empty left hand; only slots
        change, and the gladiator's second long sword stays in the left hand."""
        old, new = ravager.GEAR_TABLE, ravager.gear_table_fixed()
        self.assertEqual(len(old), 35 * 3)
        entries = lambda t: [(struct.unpack_from("<H", t, 3 * n)[0], t[3 * n + 2]) for n in range(35)]
        before, after = entries(old), entries(new)
        self.assertEqual([o for o, _ in before], [o for o, _ in after])
        changed = {n: (before[n][1], after[n][1]) for n in range(35) if before[n] != after[n]}
        self.assertEqual(changed, {2: (3, 10), 3: (10, 3), 7: (10, 3), 0x0A: (10, 3), 0x16: (3, 10),
                                   0x17: (10, 3), 0x1B: (10, 3)})
        self.assertEqual(after[0x16], (842, 10))  # (the fighter's +1 shield)
        self.assertEqual(after[0x17], (633, 3))   # (its +1 long sword)
        self.assertEqual(after[0x13], (633, 10))  # (the gladiator's second)

    @unittest.skipUnless(WOTR, "DSUN_WOTR: the player's Wake of the Ravager folder")
    def test_coin_heap_name(self):
        """The heap of 350 coins, on the ground and in two people's things, is named Coins; the fountain keeps its name."""
        with open(os.path.join(WOTR, ravager.OBJECTS_FILE), "rb") as f:
            own = gff.read_gff(f.read())
        made = ravobjects.coin_heap_name(own)
        self.assertEqual({n for _, n in made}, {365, 516, 908})
        for key, chunk in made.items():
            changed = [(a, b) for a, b in zip(own[key], chunk) if a != b]
            self.assertEqual(changed, [(9, 8)] * len(changed))
            self.assertEqual(len(own[key]), len(chunk))
        self.assertEqual(ravobjects.coin_heap_name(made), {})

    @unittest.skipUnless(WOTR, "DSUN_WOTR: the player's Wake of the Ravager folder")
    def test_item_prices(self):
        """The items whose price was out of line are at itemprices.SEQUEL_PRICES' wherever they are, and nothing else
        changes; a gladiator's coins (516) keep their mended name."""
        with open(os.path.join(WOTR, ravager.OBJECTS_FILE), "rb") as f:
            data = f.read()
        own = gff.read_gff(data)
        made = ravobjects.item_prices(own)
        self.assertLess({("RDFF", n) for n in (153, 203, 320, 514, 516, 611)}, set(made))  # (bone cahulaks among them)
        moved = set()
        for key, chunk in made.items():
            for old, new in zip(dataitems.records(own[key])[0], dataitems.records(chunk)[0]):
                if old != new:
                    price, = struct.unpack_from("<H", new.data, itemprices.VALUE)
                    self.assertEqual(new.data, itemprices.repriced(old.data, price))
                    self.assertEqual(itemprices.sequel_price(old.data), price)
                    moved.add((struct.unpack_from("<H", old.data, itemprices.VALUE)[0], price))
        self.assertEqual(moved, {(1, 12), (7, 30), (15, 25), (20, 1), (200, 48), (250, 24), (250, 1800), (500, 50), (1500, 250),
                                 (8000, 45000)})
        whole = gff.read_gff(ravager.objects_fixed(data)[0])
        self.assertEqual(ravobjects.item_prices(whole), {})
        self.assertEqual(ravobjects.coin_heap_name(whole), {})

    @unittest.skipUnless(WOTR, "DSUN_WOTR: the player's Wake of the Ravager folder")
    def test_area_maps_fit_their_frame(self):
        from dsloader import ravmaps, sequelicons
        with open(os.path.join(WOTR, ravager.RESOURCE_FILE), "rb") as f:
            made = ravmaps.chunks(gff.read_gff(f.read()), WOTR)
        self.assertEqual({n: ravmaps.size(chunk) for (_, n), chunk in made.items()},
                         {20128: (139, 139), 20134: (186, 77), 21450: (91, 139), 21528: (186, 27),
                          21751: (149, 139), 21752: (53, 139),  # (Cloud Tops: the last two)
                          21625: (186, 111), 21626: (186, 109), 21650: (74, 139), 21651: (148, 139)})  # (recoloured)
        for region in (61, 62):  # (no dot left in the magenta of a colour the region's palette leaves unset)
            colours = ravmaps._colours(WOTR, region)
            for view in (0, 1):
                rows = sequelicons.decode(made["BMP ", ravmaps.FIRST + ravmaps.VIEWS * region + view])
                self.assertNotIn(ravmaps.UNSET, {tuple(colours[p]) for row in rows for p in row if p})

    def test_area_map_made_smaller(self):
        from dsloader import ravmaps
        colours = [(n, n, n) for n in range(256)]
        self.assertEqual(ravmaps.smaller([[10, 30], [None, None]], 1, 1, colours), [[10]])
        self.assertEqual(ravmaps.smaller([[10, 20, 30], [10, 20, 30]], 1, 1, colours), [[20]])
        self.assertEqual(ravmaps.smaller([[None, None, 9]], 1, 1, colours), [[None]])
        self.assertEqual(ravmaps.fitted(243, 36), (186, 27))

    def test_unset_colours_of_an_area_map(self):
        from dsloader import ravmaps
        colours = [(n, n, n) for n in range(256)]
        core = list(colours)
        colours[48], core[48] = ravmaps.UNSET, (100, 101, 100)
        self.assertEqual(ravmaps.recoloured([[48, None, 10, 60]], colours, core), [[100, None, 10, 60]])

    @unittest.skipUnless(WOTR, "DSUN_WOTR: the player's Wake of the Ravager folder")
    def test_mind_bar_bracelet(self):
        """The crypt's bracelet (31412) holds Mental Barrier in the game; the copy makes it Mind Bar's, and changes
        nothing else of it."""
        data = open(os.path.join(WOTR, ravager.OBJECTS_FILE), "rb").read()
        copy, done = ravager.objects_fixed(data)
        self.assertIn(ravobjects.MIND_BAR_FIX, done)
        old, new = (dataitems.records(gff.read_gff(d)[("RDFF", ravobjects.MIND_BAR_BRACELET)])[0][0].data for d in (data, copy))
        expected = bytearray(old)
        for at in (2, 0x10):
            self.assertEqual(struct.unpack_from("<H", old, at)[0], ravobjects.MENTAL_BARRIER_POWER)
            struct.pack_into("<H", expected, at, ravobjects.MIND_BAR_POWER)
        self.assertEqual(new, bytes(expected))
        self.assertEqual(ravobjects.mind_bar_bracelet(gff.read_gff(copy)), {})  # (once only)
        self.assertNotIn(ravobjects.MIND_BAR_FIX, ravager.objects_fixed(data, {ravobjects.MIND_BAR_FIX})[1])

    @unittest.skipUnless(WOTR, "DSUN_WOTR: the player's Wake of the Ravager folder")
    def test_the_clouds_mounds_are_drawn(self):
        """The six mounds a giant bursts out of had a picture of 64,828 bytes, which the game never draws."""
        with open(os.path.join(WOTR, "OBJEX.GFF"), "rb") as f:
            data = f.read()
        was, copy = gff.read_gff(data), ravager.objects_fixed(data)[0]
        made, key = gff.read_gff(copy), ("BMP ", ravobjects.MOUND_PICTURE)
        self.assertFalse(picturelimit.fits(was[key], True))
        self.assertTrue(picturelimit.fits(made[key], True))
        before, after = (chunks["SCMD", ravobjects.MOUND_PICTURE] for chunks in (was, made))
        self.assertEqual(len(before), len(after))
        for frame, at in enumerate(range(72, len(after), 8)):  # (as long as before, each frame one of the game's)
            self.assertEqual(before[at + 1:at + 8], after[at + 1:at + 8])
            self.assertEqual(art.decode_frame(made[key], after[at]),
                             art.decode_frame(was[key], ravobjects.MOUND_SHOWN[frame]))

    @unittest.skipUnless(WOTR, "DSUN_WOTR: the player's Wake of the Ravager folder")
    def test_no_animation_without_a_step(self):
        """The game plays a script's step 0 even where it has none, from whatever lies in memory: the Lower Mines stood
        still at the Hourglass. The one script without a step gets one that draws nothing (FFh) and stays (bit 2)."""
        with open(os.path.join(WOTR, "OBJEX.GFF"), "rb") as f:
            data = f.read()
        bare = {key for key, chunk in gff.read_gff(data).items() if key[0] == "SCMD" and len(chunk) < 80}
        self.assertEqual(bare, {("SCMD", 3626)})
        copy, done = ravager.objects_fixed(data)
        self.assertIn(ravobjects.STILL_SCRIPT_FIX, done)
        made = gff.read_gff(copy)
        self.assertEqual(made["SCMD", 3626], b"\xff" * 72 + bytes((0xFF, 0, 2, 0, 0, 0, 0, 0)))
        self.assertFalse([key for key, chunk in made.items() if key[0] == "SCMD" and len(chunk) < 80])
        self.assertEqual(ravobjects.still_script(made), {})

    def test_item_names(self):
        """The helper's header names ITEM_NAMES (+196) and its room (+198), as ravager has them; the mod's
        names land at their places (the Short Sword, SL's 144h, at 258)."""
        exe = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos",
                                "DSCLOG2.EXE"), "rb").read()
        image, hdr, tail, _ = helper_parts(exe)
        off, count = struct.unpack_from("<HH", image, hdr + ravager.RAV_TSR_NAMES_OFF)
        self.assertEqual(count, ravager.NAME_STORAGE_ROWS)
        self.assertEqual(image[tail + off:tail + off + count * ravager.NAME_KEPT],  # (in the tail)
                         bytes(count * ravager.NAME_KEPT))
        table = ravager.item_names()
        self.assertEqual(ravager.mod_name(npcitems.SHORT_SWORD), 258)
        place = (258 - 256) * ravager.NAME_KEPT
        self.assertEqual(table[place:place + 12], b"Short Sword\0")
        self.assertTrue(len(table) == count * ravager.NAME_KEPT)

    def test_screens_sites(self):
        """The DAM lines, the Effects screen's lines and the Look box's whole description are DSCLOG2's sites
        70-75 (the kits' take 60 up, the kit pages 62-69), each a routine in its SITE_TABLE, and the
        header's +158 points at LOOK_FULL (700 zeros in the tail)."""
        from dsloader import dicelog
        sites = {"dam_line": 70, "missile_line": 71, "view_dam": 72, "ef_rows": 73, "ef_click": 74, "unlook": 75}
        for name, number in sites.items():
            p = next(p for p in ravager.PATCHES if p.name == name)
            self.assertEqual(p.replacement[:3], bytes((0xCD, ravager.VEC_SITE, number)), name)
        src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos",
                                "dsclog2.asm")).read()
        for name, number in sites.items():
            self.assertRegex(src, r"\n        dw %s +; %d SITE_" % (name, number))
        exe = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos",
                                ravager.HELPER_EXE), "rb").read()
        image, hdr, tail, _ = helper_parts(exe)
        full = tail + struct.unpack_from("<H", image, hdr + dicelog.TSR_LOOK_FULL_OFF)[0]
        self.assertGreater(full, tail + 16)
        self.assertEqual(image[full:full + dicelog.LOOK_FULL_SIZE], bytes(dicelog.LOOK_FULL_SIZE))

    def test_helper_has_the_use_probes(self):
        """DSCLOG2 hooks the spell slots' two interrupts, and its header's +148 points at SLOTS_TEXT
        (zeros, four members' worth, in the tail)."""
        from dsloader import dicelog
        exe = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos",
                                ravager.HELPER_EXE), "rb").read()
        image, hdr, tail, _ = helper_parts(exe)
        self.assertEqual(hdr % 16, 0)
        slots = tail + struct.unpack_from("<H", image, hdr + dicelog.TSR_SLOTS_OFF)[0]
        self.assertGreater(slots, tail + 16)
        self.assertEqual(image[slots:slots + 4 * dicelog.SLOTS_SIZE], bytes(4 * dicelog.SLOTS_SIZE))
        vectors = helper_vectors(exe)
        self.assertTrue({ravager.VEC_USE, ravager.VEC_WIN} <= vectors)
        self.assertTrue({ravager.VEC_ITEM_BOX, ravager.VEC_CHAR} <= vectors)
        for name, vec in (("use", ravager.VEC_USE), ("window", ravager.VEC_WIN), ("item_box", ravager.VEC_ITEM_BOX), ("inventory", ravager.VEC_CHAR)):
            p = next(p for p in ravager.PATCHES if p.name == name)
            self.assertEqual(p.replacement, bytes((0xCD, vec)) + b"\x90" * (len(p.original) - 2))

    def test_helper_has_the_labels(self):
        """DSCLOG2 hooks the labels' three interrupts (the scroll's segment kept as an immediate for the
        relocation); its header has DSCLOG's DAC offset (+238) and LBL_SLOTS (+1838, zeros, in the
        tail), its +1834 the tail's segment, which it sets as it loads."""
        from dsloader import combatlog, labels
        exe = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos",
                                ravager.HELPER_EXE), "rb").read()
        image, hdr, tail, install = helper_parts(exe)
        self.assertGreater(struct.unpack_from("<H", image, hdr + combatlog.TSR_DAC)[0], 0x10)
        seg, paras, off = struct.unpack_from("<HHH", image, hdr + labels.TSR_TAIL_SEG)
        self.assertEqual((seg, paras * 16), (0, tail))
        self.assertGreater(off, 0)
        off += tail
        self.assertEqual(image[off:off + labels.SLOTS * labels.SIZE], bytes(labels.SLOTS * labels.SIZE))
        self.assertLessEqual(off + labels.SLOTS * labels.SIZE, install)
        vectors = helper_vectors(exe)
        self.assertTrue({ravager.VEC_CAST, ravager.VEC_SCROLL, ravager.VEC_TICK} <= vectors)
        by = {p.name: p for p in ravager.PATCHES}
        self.assertEqual(by["spell_cast"].replacement, bytes((0xCD, ravager.VEC_CAST, 0x90)))
        self.assertEqual(by["tick"].replacement, bytes((0xCD, ravager.VEC_TICK)) + b"\x90" * 3)
        self.assertEqual(by["scroll"].replacement, bytes((0xCD, ravager.VEC_SCROLL, 0xA9)))

    def test_helper_has_the_panel(self):
        """DSCLOG2 hooks the panel's flip and pointer interrupts; its header has DSCLOG's panel fields:
        the picture's offset in the far block (+140, after the ring and the palette, room for
        PANEL_H_MOST rows), its segment set as it loads (+328: 0 in the file), its place (+344)."""
        from dsloader import combatlog, ravlog
        exe = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos",
                                ravager.HELPER_EXE), "rb").read()
        image = exe[32:]
        hdr = image.find(b"DSCLOGR1")
        dac = struct.unpack_from("<H", image, hdr + combatlog.TSR_DAC)[0]
        off = struct.unpack_from("<H", image, hdr + combatlog.TSR_PANEL_OFF)[0]
        self.assertEqual(off, dac + 768)
        self.assertLess(off + combatlog.PANEL_W * ravlog.PANEL_H_MOST, 0xFFF0)  # (in the HMA)
        self.assertEqual(struct.unpack_from("<H", image, hdr + combatlog.TSR_PANEL_SEG)[0], 0)
        self.assertEqual(struct.unpack_from("<HH", image, hdr + combatlog.TSR_PANEL_TOP),
                         (combatlog.PANEL_Y0, combatlog.PANEL_H))
        vectors = helper_vectors(exe)
        self.assertTrue({ravager.VEC_FLIP, ravager.VEC_POINTER} <= vectors)
        by = {p.name: p for p in ravager.PATCHES}
        self.assertEqual(by["panel_flip"].replacement, bytes((0xCD, ravager.VEC_FLIP)) + b"\x90" * 6)
        self.assertEqual(by["pointer"].replacement, bytes((0xCD, ravager.VEC_POINTER, 0x90, 0x90)))
        self.assertEqual(by["centre"].replacement, bytes((0xCD, ravager.VEC_CENTRE, 0x90, 0x90, 0x90)))
        for n in ("follow_1", "follow_2", "follow_3"):
            self.assertEqual(by[n].replacement, bytes((0xCD, ravager.VEC_FOLLOW, 0x90)))

    def test_helper_pans_to_the_chosen_enemy(self):
        """DSCLOG2 has DSCLOG's PAN_X and PAN_Y (+230, +232: zeros in the file, targeting.TSR_PAN), PAN_TICK
        called from PROBE_SCROLL and kept resident (before RESIDENT_END), and the Loader makes the two words
        writable with Tab's (RavDiceLog._target_ranges); with DSUN_WOTR, the game's centring routine (file
        219E3h, VIEW_AGAIN's CENTRE) starts as PAN_TICK has it: x less 160 and y less 100, rounded to 8, to
        the view's top left (DS:1408h, 140Ah), then kept inside the map's limits (DS:14D7h to 14DDh)."""
        import inspect
        from dsloader import ravlog, targeting
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        image = open(os.path.join(here, "dos", ravager.HELPER_EXE), "rb").read()[32:]
        hdr = image.find(b"DSCLOGR1")
        self.assertEqual(struct.unpack_from("<HH", image, hdr + targeting.TSR_PAN), (0, 0))
        src = open(os.path.join(here, "dos", "dsclog2.asm")).read()
        self.assertRegex(src, r"\npan_x +dw 0 +; \+%d " % targeting.TSR_PAN)
        self.assertRegex(src, r"\npan_y +dw 0 +; \+%d " % (targeting.TSR_PAN + 2))
        scroll = src[src.index("\nprobe_scroll:"):]
        self.assertIn("call pan_tick", scroll[:scroll.index("iret")])
        self.assertLess(src.index("\npan_tick:"), src.index("\nresident_end:"))
        self.assertIn("targeting.TSR_PAN", inspect.getsource(ravlog.RavDiceLog._target_ranges))
        if WOTR:
            exe = open(os.path.join(WOTR, "DSUN.EXE"), "rb").read()
            self.assertEqual(exe[0x219E3:0x219E3 + 15], bytes.fromhex("558bec8b46060560ff25f8ffa30814"))
            self.assertEqual(exe[0x219E3 + 0x1E:0x219E3 + 0x22], bytes.fromhex("3b06d714"))
            self.assertEqual(exe[0x219E3 + 0x54:0x219E3 + 0x58], bytes.fromhex("3b06dd14"))

    def test_item_fields(self):
        """SL's item power (a byte at 0Fh) is the sequel's word at 10h; from SL's 10h on, two bytes on."""
        self.assertEqual([ravager.item_field(sl) for sl in (0x0A, 0x0E, 0x0F, 0x10, 0x11, 0x12, 0x14, 0x15)],
                         [0x0A, 0x0E, 0x10, 0x12, 0x13, 0x14, 0x16, None])


    def test_path_writes_dot_backslash_at_its_ds(self):
        p = next(p for p in ravager.PATCHES if p.name == "path")
        self.assertEqual(p.replacement[:6], bytes.fromhex("c706f244") + b".\\")
        self.assertEqual(len(p.replacement), len(p.original))

    def test_spell_fixes_are_gamepatch_patches_in_its_records(self):
        names = {p.name for p in gamepatch.PATCHES}
        for name, (spell, field) in ravager.SPELL_FIXES.items():
            self.assertIn(name, names)
            self.assertLess(spell, ravager.SPELL_COUNT)
            self.assertLessEqual(field + len(next(p for p in gamepatch.PATCHES if p.name == name).original), 32)
        # (SSI fixed these two itself: not in the table)
        self.assertNotIn("dispel_effect", ravager.SPELL_FIXES)
        self.assertNotIn("bestow_curse_save", ravager.SPELL_FIXES)

    def test_a_spell_fix_of_another_length_is_refused(self):
        """A spell fix whose new bytes are not as many as the record's would move all of RESOURCE.GFF after it:
        the start then stopped under another fix's name (as if the player's file were not the GOG release's) or
        at a "Truncated GFF". Refused by its own name now, switched off or not, in Shattered Lands' fixes for
        the sequel's records (SPELL_FIXES, gamepatch's patches) and the sequel's own (RAV_SPELL_FIXES)."""
        from unittest.mock import patch
        from test_core import build_gff
        records = {}
        for name, (spell, field) in ravager.SPELL_FIXES.items():
            was = ravager._SL[name].original
            records.setdefault(spell, bytearray(ravager.SPELL_SIZE))[field:field + len(was)] = was
        for spell, field, was, _ in ravager.RAV_SPELL_FIXES.values():
            records.setdefault(spell, bytearray(ravager.SPELL_SIZE))[field:field + len(was)] = was
        data = build_gff({("DATA", spell): bytes(record) for spell, record in records.items()})
        fixed, done = ravager.spell_fixed(data)  # (the tables as they are: every fix goes in, nothing moves)
        self.assertEqual((len(fixed), len(done)), (len(data), len(ravager.SPELL_FIXES) + len(ravager.RAV_SPELL_FIXES) + 1))
        for name in (next(iter(ravager.RAV_SPELL_FIXES)), list(ravager.RAV_SPELL_FIXES)[-1]):
            spell, field, was, now = ravager.RAV_SPELL_FIXES[name]
            for wrong in (now + b"\0", now[:-1]):
                for skip in (frozenset(), frozenset({name})):
                    with self.subTest(name, replacement=len(wrong), off=bool(skip)), \
                            patch.dict(ravager.RAV_SPELL_FIXES, {name: (spell, field, was, wrong)}):
                        with self.assertRaisesRegex(ravager.RavagerError, f"{name} puts {len(wrong)} bytes in place of {len(was)}"):
                            ravager.spell_fixed(data, skip)
        for name in (next(iter(ravager.SPELL_FIXES)), list(ravager.SPELL_FIXES)[-1]):
            p = ravager._SL[name]
            for wrong in (p.replacement + b"\0", p.replacement[:-1]):
                for skip in (frozenset(), frozenset({name})):
                    with self.subTest(name, replacement=len(wrong), off=bool(skip)), \
                            patch.dict(ravager._SL, {name: p._replace(replacement=wrong)}):
                        with self.assertRaisesRegex(ravager.RavagerError, f"{name} puts {len(wrong)} bytes in place of {len(p.original)}"):
                            ravager.spell_fixed(data, skip)

    def test_a_script_fix_of_another_length_is_refused(self):
        """The same for the scripts' fixes in GPLDATA.GFF's copy (ravscripts.SCRIPT_FIXES, each "same-length" by
        its table's word only until now)."""
        from unittest.mock import patch
        from test_core import build_gff
        from dsloader import scriptfixes
        chunks = {}
        for chunk, offset, original, _ in ravscripts.SCRIPT_FIXES.values():
            code = chunks.setdefault(ravscripts.script_key(chunk), bytearray())
            code.extend(bytes(max(0, offset + len(original) - len(code))))
            code[offset:offset + len(original)] = original
        data = build_gff({key: bytes(code) for key, code in chunks.items()})
        rest = frozenset({r.what for r in ravscripts.SCRIPT_DETOURS + ravscripts.MASTER_DETOURS} | {ravportraits.SKIP}
                         | {scriptfixes.text_name(t[0], t[1]) for t in ravscripts.TEXT_FIXES})  # (not these tests')
        fixed, done = ravscripts.script_fixed(data, rest)
        self.assertEqual((len(fixed), done), (len(data), list(ravscripts.SCRIPT_FIXES)))
        for name in (next(iter(ravscripts.SCRIPT_FIXES)), list(ravscripts.SCRIPT_FIXES)[-1]):
            chunk, offset, original, replacement = ravscripts.SCRIPT_FIXES[name]
            for wrong in (replacement + b"\0", replacement[:-1]):
                for skip in (rest, rest | {name}):
                    with self.subTest(name, replacement=len(wrong), off=name in skip), \
                            patch.dict(ravscripts.SCRIPT_FIXES, {name: (chunk, offset, original, wrong)}):
                        with self.assertRaisesRegex(ravager.RavagerError,
                                                    f"{name} puts {len(wrong)} bytes in place of {len(original)}"):
                            ravscripts.script_fixed(data, skip)

    def test_switches_gone_leave_nothing_out(self):
        """The switches gone from the Options tab (game.ALWAYS_ON: the spells as the manual has them,
        spells kept on the Effects screen and the rest) leave nothing out of the sequel's copy, whatever
        an older settings file says, as in Shattered Lands. The sequel alone still read two of them.
        Its own manual patches are in its table by name."""
        gone = {key: False for key in game.ALWAYS_ON | frozenset(game.ALWAYS_ON_OLD_NAMES)}
        with recompiled():
            for settings in ({}, {"spells_manual": False}, {"effects_kept": False}, gone):
                self.assertEqual(ravager.skipped(settings), frozenset(), settings)
        self.assertLessEqual(set(ravager.RAV_SPELLS_MANUAL), {p.name for p in ravager.PATCHES})

    def test_conf_lines(self):
        lines = ravager.conf_lines(r"C:\GOG\Ravager", r"C:\mod\dos", cd=r"C:\GOG\Ravager\game.ins",
                                   game_end="GAMEEND.COM")
        self.assertIn("ems=false", lines)
        self.assertIn(r'mount c "C:\GOG\Ravager"', lines)
        self.assertIn(r'imgmount f "C:\GOG\Ravager\game.ins" -t iso', lines)
        self.assertIn(r'mount d "C:\mod\dos"', lines)
        self.assertLess(lines.index(r"d:\umbplus.com"), lines.index(r"lh d:\dsclog2.exe"))
        self.assertLess(lines.index(r"lh d:\dsclog2.exe"), lines.index(r"d:\dsunlog2.exe -W0 -L"))
        self.assertLess(lines.index("c:"), lines.index(r"d:\dsunlog2.exe -W0 -L"))
        self.assertEqual(lines[-3:], [r"d:\gameend.com", "exit", ""])

    def test_not_a_wotr_dir(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(ravager.is_wotr_dir(d))
            with open(os.path.join(d, "DSUN.EXE"), "wb") as f:
                f.write(b"\0" * gamepatch.GOG_SIZE)  # (Shattered Lands' size)
            self.assertFalse(ravager.is_wotr_dir(d))
            with open(os.path.join(d, "DSUN.EXE"), "wb") as f:
                f.write(b"\0" * ravager.WOTR_SIZE)
            self.assertTrue(ravager.is_wotr_dir(d))

    def test_launch_takes_the_sequel_its_own_way(self):
        """_launch hands a Wake of the Ravager folder to _launch_wotr (its own DOSBox config)."""
        called = []
        real = launch._launch_wotr
        launch._launch_wotr = lambda game_dir, settings, build_only=False: called.append(game_dir) or ("proc", "why")
        try:
            with tempfile.TemporaryDirectory() as d:
                with open(os.path.join(d, "DSUN.EXE"), "wb") as f:
                    f.write(b"\0" * ravager.WOTR_SIZE)
                self.assertEqual(launch._launch(d, {}), ("proc", "why"))
                self.assertEqual(called, [d])
        finally:
            launch._launch_wotr = real

    def test_start_forgets_shattered_lands_left_out(self):
        """What Shattered Lands' last start left out isn't said again after the sequel's start (it showed
        a SEGOBJEX warning that was Shattered Lands', 2026-11-26)."""
        launch.LEFT_OUT[:] = ["the new items, people and icons (SEGOBJEX.GFF: Shattered Lands')"]
        self.addCleanup(launch.LEFT_OUT.clear)
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(launch.LaunchError):  # (no GOG DOSBox in it: the start stops there)
                launch._launch_wotr(d, {})
        self.assertIsNone(launch.left_out_line())


class RestartTests(unittest.TestCase):
    def test_restart_jumps_land(self):
        """The game menu's RESTART (ravager.RESTART_PATCHES): every jump and call in the rewritten code reaches
        what the game's own did (the window's way out, EXIT: SAVE's save, the tests' paths), RESTART's to the flag."""
        p = {x.name: x for x in ravager.RESTART_PATCHES}

        def target(patch, at):  # (a jump or call at file offset AT in PATCH's replacement)
            code, i = patch.replacement, at - patch.offset
            if code[i] in (0xE8, 0xE9):
                return at + 3 + int.from_bytes(code[i + 1:i + 3], "little", signed=True)
            return at + 2 + int.from_bytes(code[i + 1:i + 2], "little", signed=True)
        exit_menu, answer, pushes = p["restart_exit_menu"], p["restart_answer"], p["restart_button_save"]
        self.assertEqual([target(exit_menu, a) for a in (0x67FCF, 0x67FD2, 0x67FD4, 0x67FDB, 0x67FE3, 0x67FEA, 0x67FF2)],
                         [0x67FD6, 0x67FDE, 0x67FF4, 0x68093, 0x67FEA, 0x682ED, 0x68062])
        self.assertEqual([target(answer, a) for a in (0x6807B, 0x6807E, 0x68081, 0x68083)],
                         [0x68086, 0x68093, 0x68004, 0x67FE5])
        left = next(x for x in ravager.PATCHES if x.name == "question_left")  # (the question left: the map's button off,
        self.assertEqual([target(left, a) for a in (0x68004, 0x68001)], [0x67FF4, 0x680A0])  # then the menu drawn)
        self.assertEqual([target(pushes, a) for a in (0x6805E, 0x68060)], [0x68062, 0x67FED])
        self.assertEqual(exit_menu.replacement[0x67FE5 - exit_menu.offset:][:5], bytes.fromhex("c606fb1301"))
        text = p["restart_text"]
        for at, word in ((ravager.RESTART_TEXT, b"RESTART\0"), (ravager.RESTART_TITLE, b"LOAD/RESTART GAME\0")):
            self.assertEqual(text.replacement[at - 0xF16:][:len(word)], word)
        self.assertEqual(p["restart_button"].replacement[2:], struct.pack("<H", ravager.RESTART_TEXT))
        self.assertIn(b"\xba" + struct.pack("<H", ravager.RESTART_TITLE), exit_menu.replacement)


class JumpIntoSiteTests(unittest.TestCase):
    """A near jump from outside a patch must not land past a patch's first byte: there it runs the
    middle of the patch's INT and its site number (spell_hit's "immune" exit quit the game). The three
    such jumps of the game's are sent to the same epilogue elsewhere in their segment."""
    REDIRECTS = {  # name: (the patch the jump landed in, the epilogue's bytes)
        "window_fail": ("window", bytes.fromhex("5ec9cb")),
        "spell_hit_immune": ("spell_hit", bytes.fromhex("5f5ec9cb")),
        "thief_skill_armour_out": ("thief_skill_armour", bytes.fromhex("5f5ec9cb")),
    }

    @staticmethod
    def target(at: int, code: bytes) -> int:
        """The file offset a 3-byte "jmp rel16" at AT goes to."""
        assert code[0] == 0xE9
        return at + 3 + struct.unpack("<h", code[1:3])[0]

    def test_redirects(self):
        by_name = {p.name: p for p in ravager.PATCHES}
        for name, (site, epilogue) in self.REDIRECTS.items():
            p, s = by_name[name], by_name[site]
            old, new = self.target(p.offset, p.original), self.target(p.offset, p.replacement)
            self.assertTrue(s.offset < old < s.offset + len(s.replacement), name)  # (the jump's old place)
            self.assertEqual(s.original[old - s.offset:], epilogue[:s.offset + len(s.original) - old], name)
            self.assertLess(abs(new - p.offset), 0x800, name)  # (near: the same routine's segment)

    @unittest.skipUnless(WOTR, "DSUN_WOTR: the player's Wake of the Ravager folder")
    def test_in_the_program(self):
        """Each redirect lands on its epilogue, left unpatched, and a scan of every "jmp rel16" of the
        patched program finds none from outside a patch landing in one past its first byte (a byte scan:
        calls and short jumps found the same way were all data or mid-instruction bytes, checked against
        a disassembly)."""
        exe = open(os.path.join(WOTR, "DSUN.EXE"), "rb").read()
        patched = gamepatch.patched(exe, patches=ravager.PATCHES, size=ravager.WOTR_SIZE)
        by_name = {p.name: p for p in ravager.PATCHES}
        covered, inside = set(), {}
        for p in ravager.PATCHES:
            covered.update(range(p.offset, p.offset + len(p.replacement)))
            for k in range(1, len(p.replacement)):
                if p.replacement[k:] != p.original[k:]:
                    inside[p.offset + k] = p.name
        for name, (_, epilogue) in self.REDIRECTS.items():
            new = self.target(by_name[name].offset, by_name[name].replacement)
            self.assertEqual(patched[new:new + len(epilogue)], epilogue, name)
            self.assertFalse(covered & set(range(new, new + len(epilogue))), name)
        found = []
        for m in re.finditer(rb"\xe9", patched[0x5200:]):
            at = 0x5200 + m.start()
            if not covered & {at, at + 1, at + 2} and self.target(at, patched[at:at + 3]) in inside:
                found.append(hex(at))
        # (text_at_edge's two, SL's 15CFFh and 15D06h: the middles of "shr cx,1" twice, then the jumps of item_moves'
        # routine to its loop's end, "inc di / cmp di,[bp-2]", which the patch keeps in its place, and 854D2h, the middle of a "sub")
        lands_whole = [0x1822F, 0x18236, 0x8546A, 0x8547D, 0x8549D, 0x854C5, 0x854D2, 0x85524, 0x855A4]
        self.assertEqual(found, [hex(at) for at in lands_whole])
        # (and in the game's own program, the redirects' three jumps and no others)
        others = covered - {by_name[n].offset + k for n in self.REDIRECTS for k in range(3)}
        found = [hex(at) for at in (0x5200 + m.start() for m in re.finditer(rb"\xe9", exe[0x5200:]))
                 if self.target(at, exe[at:at + 3]) in inside and not others & {at, at + 1, at + 2}
                 and at not in lands_whole]
        self.assertEqual(sorted(found), sorted(hex(by_name[n].offset) for n in self.REDIRECTS))


class ItemTypeTests(unittest.TestCase):
    def test_wotr_type(self):
        """The mod's metal short sword (SL 115) in the sequel's 15 bytes: the words as bytes, the rest moved up."""
        self.assertEqual(ravager.wotr_type(npcitems.TYPES[0]).hex(), "01301efa040501010601000072160001"[:30])
        self.assertEqual(ravager.mod_type(game.SHORT_SWORD_TYPE), 102)
        with self.assertRaises(ravager.RavagerError):
            ravager.wotr_type(bytes(2) + struct.pack("<H", 300) + bytes(16))

    def test_objects_fixed(self):
        from test_ravtransfer import _gff
        data = _gff({("ALL ", 4): bytes(range(102)) * 15, ("ALL ", 5): b"names", ("OJFF", 1): b"o" * 16})
        out, done = ravager.objects_fixed(data, {"weights", "materials"})
        got = gff.read_gff(out)
        self.assertEqual((done, len(got[("ALL ", 4)]) // 15, got[("ALL ", 5)]), (["mod_types"], ravager.RAV_TYPE_COUNT, b"names"))
        self.assertEqual(got[("ALL ", 4)][102 * 15:103 * 15], ravager.wotr_type(npcitems.TYPES[0]))
        self.assertEqual(ravager.objects_fixed(data, {"mod_types", "weights", "materials"}), (data, []))
        with self.assertRaises(ravager.RavagerError):  # (a table whose weights aren't SSI's)
            ravager.objects_fixed(data)
        with self.assertRaises(ravager.RavagerError):
            ravager.objects_fixed(_gff({("ALL ", 4): bytes(15)}))


    END = dataitems.HEADER.pack(dataitems.END, 0, 0, 0, 0, 0)

    def test_devourer_objects(self):
        """Only a creature record named as an intellect devourer gets the resistance class (+0Fh), once."""
        name_at = ravager.creature_field(game.CREATURE_NAME)
        def creature(name, cls=4):
            rec = bytearray(ravager.CREATURE_SIZE); rec[0x0F] = cls
            rec[name_at:name_at + len(name)] = name
            return bytes(rec)
        end = b"\xff" + bytes(9)
        chunks = {("RDFF", 1): dataitems.chunk([dataitems.Record(1, 0, 1, 1, 0, creature(b"Int.Devourer"))], end),
                  ("RDFF", 2): dataitems.chunk([dataitems.Record(1, 0, 1, 2, 0, creature(b"Draxan"))], end),
                  ("RDFF", 3): dataitems.chunk([dataitems.Record(1, 0, 1, 3, 0, creature(b"Int. Devourer",
                                                                                         ravobjects.DEVOURER_CLASS))], end),
                  ("OJFF", 1): b"o" * 16}
        out = ravobjects.devourer_objects(chunks)
        self.assertEqual(list(out), [("RDFF", 1)])
        self.assertEqual(dataitems.records(out[("RDFF", 1)])[0][0].data[0x0F], ravobjects.DEVOURER_CLASS)

    def test_retyped_objects(self):
        """Dragonsbane (675) of the sequel's metal long sword (97): its item's type word and its copy of the
        type (number and record, ALL 4's); an object not SSI's (another type) is left as it is."""
        types = bytes(k % 256 for k in range(ravager.GAME_TYPES) for _ in range(ravager.TYPE_SIZE))
        item = bytearray(23)
        struct.pack_into("<hH", item, 0, -675, 0)
        struct.pack_into("<H", item, 0x0A, 73)
        rdff = dataitems.chunk([dataitems.Record(1, 0, 1, 366, 0, bytes(item)),
                                dataitems.Record(3, 0, ravager.TYPE_KIND_RECORD, 73, 5, types[73 * 15:74 * 15])], self.END)
        got = ravager.retyped_objects({ravager.TYPES_CHUNK: types, ("RDFF", 675): rdff})
        recs, _ = dataitems.records(got[("RDFF", 675)])
        self.assertEqual(struct.unpack_from("<H", recs[0].data, 0x0A)[0], 97)
        self.assertEqual((recs[1].number, recs[1].data), (97, types[97 * 15:98 * 15]))
        struct.pack_into("<H", item, 0x0A, 16)
        other = dataitems.chunk([dataitems.Record(1, 0, 1, 366, 0, bytes(item))], self.END)
        self.assertEqual(ravager.retyped_objects({ravager.TYPES_CHUNK: types, ("RDFF", 675): other}), {})

    def test_chameleon_gloves_retyped(self):
        """SSI's pair for the Chameleon Gloves (31210, type 53, which a gem and a sceptre share) takes a type of its own,
        GLOVES_OWN, Shattered Lands' record: leather (no weaker material's to-hit), a weapon worn in a hand; 53 kept."""
        types = bytes(k % 256 for k in range(ravager.GAME_TYPES) for _ in range(ravager.TYPE_SIZE))
        item = bytearray(23)
        struct.pack_into("<hH", item, 0, -31210, 0)
        struct.pack_into("<H", item, 0x0A, 53)
        rdff = dataitems.chunk([dataitems.Record(1, 0, 1, 147, 0, bytes(item)),
                                dataitems.Record(3, 0, ravager.TYPE_KIND_RECORD, 53, 5, types[53 * 15:54 * 15])], self.END)
        got = ravager.retyped_objects({ravager.TYPES_CHUNK: types, ("RDFF", 31210): rdff})
        recs, _ = dataitems.records(got[("RDFF", 31210)])
        self.assertEqual(struct.unpack_from("<H", recs[0].data, 0x0A)[0], ravager.GLOVES_OWN)
        want = ravager.wotr_type(ravager.SL_GLOVES_RECORD)
        self.assertEqual((recs[1].number, recs[1].data), (ravager.GLOVES_OWN, want))
        self.assertEqual(want[ravager.TYPE_MATERIAL], 0x05)  # (leather)
        self.assertEqual(want[0] & 1, 1)  # (a weapon, as SL's)
        table = ravager.mod_types_table(types)
        self.assertEqual(table[ravager.GLOVES_OWN * 15:(ravager.GLOVES_OWN + 1) * 15], want)
        self.assertEqual(table[53 * 15:54 * 15], types[53 * 15:54 * 15])
        self.assertEqual(len(table), ravager.RAV_TYPE_COUNT * ravager.TYPE_SIZE)

    @unittest.skipUnless(os.environ.get("DSUN_SL"), "DSUN_SL: the player's Shattered Lands folder")
    def test_chameleon_gloves_record_sls(self):
        """SL_GLOVES_RECORD is Shattered Lands' Chameleon Gloves' type (37) in the Loader's copy (itemtables)."""
        from dsloader import itemtables
        with open(os.path.join(os.environ["DSUN_SL"], "GPLDATA.GFF"), "rb") as f:
            own = gff.read_gff(f.read())
        table = itemtables.types_chunk(own[itemtables.TYPES_CHUNK])
        self.assertEqual(table[37 * 20:38 * 20], ravager.SL_GLOVES_RECORD)

    def test_bracers_objects(self):
        """The sequel's bracers (type 20: the plain, +1 and +3) the mod's Bracers of Defense AC 9, AC 4 and AC 2: its
        type, name, plus and the DMG's price, the copy of the type its (the user's, 2026-11-29)."""
        from dsloader import worldgear
        table = ravager.mod_types_table(bytes(ravager.GAME_TYPES * ravager.TYPE_SIZE))
        bod = ravager.mod_type(game.BRACERS_TYPE)

        def bracer(plus):
            item = bytearray(23)
            struct.pack_into("<H", item, 0x0A, 20)
            item[0x16] = plus
            return bytes(item)
        copy = dataitems.Record(3, 0, ravager.TYPE_KIND_RECORD, 20, 5, bytes(15))
        one = dataitems.chunk([dataitems.Record(1, 0, 1, 1, 0, bracer(1)), copy], self.END)
        three = dataitems.chunk([dataitems.Record(1, 0, 1, 1, 0, bracer(3)), copy], self.END)
        plain = dataitems.chunk([dataitems.Record(1, 0, 1, 1, 0, bracer(0)), copy], self.END)
        mixed = dataitems.chunk([dataitems.Record(1, 0, 1, 1, 0, bracer(0)),
                                 dataitems.Record(2, 0, 1, 2, 2, bracer(3)), copy], self.END)
        other = dataitems.chunk([dataitems.Record(1, 0, 1, 1, 0, bracer(2)), copy], self.END)
        got = ravager.bracers_objects({("RDFF", 1): one, ("RDFF", 2): three, ("RDFF", 3): plain, ("RDFF", 4): mixed,
                                       ("RDFF", 5): other}, table)
        self.assertEqual(set(got), {("RDFF", 1), ("RDFF", 2), ("RDFF", 3), ("RDFF", 4)})
        for key, plus, value in ((1, 6, 18000), (2, 8, 24000), (3, 1, 3000)):
            recs, _ = dataitems.records(got[("RDFF", key)])
            self.assertEqual(struct.unpack_from("<H", recs[0].data, 0x0A)[0], bod)
            self.assertEqual(struct.unpack_from("<H", recs[0].data, 0x14)[0], ravager.mod_name(worldgear.BRACERS_NAME))
            self.assertEqual((recs[0].data[0x16], struct.unpack_from("<H", recs[0].data, 6)[0]), (plus, value))
            self.assertEqual((recs[1].number, recs[1].data), (bod, table[bod * 15:(bod + 1) * 15]))
        recs, _ = dataitems.records(got[("RDFF", 4)])
        self.assertEqual([struct.unpack_from("<H", r.data, 0x0A)[0] for r in recs[:2]], [bod, bod])
        self.assertEqual(recs[2].number, bod)
        self.assertEqual(set(ravager.bracers_objects({("RDFF", 3): plain, ("RDFF", 152): plain}, table)), {("RDFF", 3)})
        # (with no new items to make the shops' pair AC 8 (ravgear.REPLACED): theirs AC 9 too, none leather left)
        self.assertEqual(set(ravager.bracers_objects({("RDFF", 3): plain, ("RDFF", 152): plain}, table, ())),
                         {("RDFF", 3), ("RDFF", 152)})
        self.assertEqual(ravager.bracers_objects({("RDFF", 1): one}, b""), {})

    @staticmethod
    def _ssi_table() -> bytes:
        """A type table with SSI's weights where RAV_WEIGHTS names them (the rest of each record its number)."""
        out = bytearray()
        for k in range(ravager.GAME_TYPES):
            rec = bytearray([k % 256] * ravager.TYPE_SIZE)
            rec[ravager.TYPE_WEIGHT] = ravager.RAV_WEIGHTS[k][0] if k in ravager.RAV_WEIGHTS else 0
            out += rec
        return bytes(out)

    def test_weights(self):
        """The Loader's weights in ALL 4's +2 (a long sword 40, the leather chest 96, the two-handed sword 150,
        SSI's 20 replaced), nothing else in the records changed, the types not named left; and every weight
        fits the sequel's byte (the mod's types too, through wotr_type)."""
        from test_ravtransfer import _gff
        table = self._ssi_table()
        got = gff.read_gff(ravager.objects_fixed(_gff({("ALL ", 4): table}), {"mod_types", ravager.NECKS_SKIP})[0])[("ALL ", 4)]
        self.assertEqual(len(got), len(table))
        for k in range(ravager.GAME_TYPES):
            old, new = table[k * 15:(k + 1) * 15], got[k * 15:(k + 1) * 15]
            self.assertEqual(old[:2] + old[3:], new[:2] + new[3:])
            self.assertEqual(new[2], ravager.RAV_WEIGHTS[k][1] if k in ravager.RAV_WEIGHTS else old[2], k)
        self.assertEqual([got[k * 15 + 2] for k in (97, 32, 101, 0, 41)], [40, 96, 150, 0, 0])
        self.assertTrue(all(0 < w <= 255 for _, w in ravager.RAV_WEIGHTS.values()))
        self.assertTrue(all(k < ravager.GAME_TYPES for k in ravager.RAV_WEIGHTS))
        self.assertEqual(ravager.weighted_table(got), got)  # (already weighed: as it is)

    def test_weights_skipped_and_guarded(self):
        """RAV_SKIP=weights leaves SSI's bytes (the control's copy); a byte neither SSI's nor the Loader's
        stops the copy (not the GOG release's table)."""
        from test_ravtransfer import _gff
        table = self._ssi_table()
        data = _gff({("ALL ", 4): table})
        self.assertEqual(ravager.objects_fixed(data, {"mod_types", "weights", ravager.NECKS_SKIP}), (data, []))
        odd = bytearray(table)
        odd[97 * 15 + 2] = 33
        with self.assertRaises(ravager.RavagerError):
            ravager.objects_fixed(_gff({("ALL ", 4): bytes(odd)}))

    def test_weights_in_objects(self):
        """Each object's copy of its type (RDFF kind 4, its number the type's) weighed as ALL 4 is; another
        record, a type past the sequel's or a copy that isn't SSI's left as it is."""
        from dsloader import dataitems
        from test_ravtransfer import _gff
        table = self._ssi_table()
        recs = [dataitems.Record(1, 0, 1, 7, 0, bytes(23)),
                dataitems.Record(3, 0, 4, 97, 5, table[97 * 15:98 * 15]),
                dataitems.Record(3, 0, 4, 101, 5, b"\x55" * 15),
                dataitems.Record(3, 0, 4, 110, 5, bytes(15))]
        chunk = dataitems.chunk(recs, dataitems.HEADER.pack(dataitems.END, 0, 0, 0, 0, 0))
        got = gff.read_gff(ravager.objects_fixed(_gff({("ALL ", 4): table, ("RDFF", 5): chunk}), {"mod_types"})[0])
        out, _ = dataitems.records(got[("RDFF", 5)])
        self.assertEqual([r.data for r in out], [bytes(23), ravager.weighted(table[97 * 15:98 * 15], 97),
                                                 b"\x55" * 15, bytes(15)])
        self.assertEqual(out[1].data[2], 40)

    def test_mod_kinds_in_dsclog2(self):
        """DSCLOG2's kind_of_type goes on past the sequel's 102 types with the mod's 44 (SL's 115-158 as
        mod_type numbers them), each SL's kind (specialize.KIND_OF_TYPE) + 1: its class restrictions,
        polearm reach and large dice take them in (KIND_TYPES)."""
        from dsloader import specialize
        asm = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos",
                                "dsclog2.asm")).read()
        body = asm[asm.index("\nkind_of_type:") + 1:]
        rows = []
        for line in body.splitlines()[1:]:
            code = line.split(";")[0].strip()
            if not code:
                continue
            if not code.startswith("db "):
                break
            rows += [int(n) for n in code[3:].split(",")]
        self.assertEqual(len(rows), ravager.DRAKE_SHIELD_OWN)  # (the last type, no weapon, has no row)
        self.assertIn("KIND_TYPES  equ %d" % len(rows), asm)
        for sl in range(game.GAME_TYPES, game.GAME_TYPES + ravager.MOD_TYPES):
            self.assertEqual(rows[ravager.mod_type(sl)], specialize.KIND_OF_TYPE.get(sl, -1) + 1, sl)
        for i, sl in enumerate(ravager.SL_EXTRA_TYPES):  # (SL's own weapon types the sequel lacks)
            self.assertEqual(rows[ravager.EXTRA_FIRST + i], specialize.KIND_OF_TYPE[sl] + 1, sl)
        self.assertEqual(ravager.rav_kinds()[ravager.EXTRA_FIRST], specialize.KINDS.index("long sword"))
        # (then the gloves, the Chitinward, the torch, the lantern and Grey's Scale's arms, no weapon kinds, and Moonlight)
        self.assertEqual(rows[ravager.GLOVES_OWN:], [0] * (ravager.MOONLIGHT_OWN - ravager.GLOVES_OWN) + [1])
        self.assertEqual(ravager.rav_kinds()[ravager.MOONLIGHT_OWN], specialize.KINDS.index("long sword"))

    def test_materials(self):
        """The sequel's club, toothed club, bow and sling of SL's materials (wood, wood, wood, leather, with the
        80h that spares them a weaker material's to-hit), in ALL 4 and the objects' copies; another byte left."""
        table = bytearray(ravager.GAME_TYPES * ravager.TYPE_SIZE)
        for t, (ssi, _) in ravager.RAV_MATERIALS.items():
            table[t * ravager.TYPE_SIZE + ravager.TYPE_MATERIAL] = ssi
        table[85 * ravager.TYPE_SIZE + ravager.TYPE_MATERIAL] = 0x40
        got = ravager.materialled_table(bytes(table))
        self.assertEqual([got[t * 15 + 4] for t in (29, 89, 18, 93, 85)], [0x80, 0x80, 0x80, 0x85, 0x40])
        self.assertEqual(ravager.materialled_table(got), got)

    def test_no_material_weapons_and_armour(self):
        """The sequel's arrows, darts, gloves, helms, Crystal Sword and Promere Hammer of no material (40h) made
        SL's (2026-11-29), the 80h kept (a weapon's exemption kept: no attack changes; the arrows and darts get SL's); SSI's bytes as the GOG release has them."""
        want = {6: (0x40, 0x80), 7: (0xC0, 0x80), 38: (0x40, 0x80), 42: (0xC0, 0x85), 86: (0xC0, 0x85),
                55: (0x40, 0x05), 56: (0xC0, 0x04), 35: (0xC0, 0x83), 81: (0xC0, 0x84)}
        for t, pair in want.items():
            self.assertEqual(ravager.RAV_MATERIALS[t], pair, t)
            self.assertTrue(pair[1] & 0x80 or not pair[0] & 0x80 or t == 56, t)  # (a weapon's exemption kept)
            self.assertFalse(pair[1] & 0x40, t)
        self.assertNotIn(53, ravager.RAV_MATERIALS)  # (a gem's and a sceptre's: the gloves take GLOVES_OWN)

    def test_extra_records_are_sls(self):
        """SL_EXTRA_RECORDS hold SL's types SL_EXTRA_TYPES' records (the bone long sword's: bone, 2 lb, a long
        sword of SL's kinds)."""
        from dsloader import restrict, specialize
        for t, rec in zip(ravager.SL_EXTRA_TYPES, ravager.SL_EXTRA_RECORDS):
            self.assertEqual(len(rec), 20)
            self.assertEqual(specialize.KINDS[specialize.KIND_OF_TYPE[t]], "long sword")
            self.assertEqual(restrict.material(rec), restrict.BONE)
            self.assertEqual(struct.unpack_from("<H", rec, 4)[0], 20)


class LayoutTests(unittest.TestCase):
    def test_fields_checked_in_memory(self):
        """The fields read from Gerakis's records in a running game (2026-11-19)."""
        self.assertEqual([ravager.creature_field(o) for o in (0, 2, 4, 6, 0x1A, 0x1B, 0x1C, 0x1D, 0x1F, 0x22, 0x28)],
                         [0, 2, 4, 6, 0x12, 0x13, 0x14, 0x15, 0x16, 0x19, 0x21])
        self.assertEqual([ravager.sheet_field(o) for o in (0, 8, 0x10, 0x12, 0x18, 0x21, 0x24, 0x37, 0x3F, 0x43, 0x45)],
                         [0, 8, 0x0E, 0x10, 0x12, 0x1B, 0x1E, 0x31, 0x39, 0x3D, 0x3F])
        for gone in (0x0E, 0x0F, 0x17, 0x3C):
            self.assertIsNone(ravager.sheet_field(gone))
        self.assertEqual([ravager.sheet_field(o) for o in (0x14, 0x15, 0x16)], [0x42, 0x43, 0x44])  # (the Loader's)

    def test_fields_fit_the_records(self):
        for o in range(0x3A):
            f = ravager.creature_field(o)
            self.assertTrue(f is None or f < ravager.CREATURE_SIZE, hex(o))
        for o in range(0x47):
            f = ravager.sheet_field(o)
            self.assertTrue(f is None or f < ravager.SHEET_SIZE, hex(o))


class PrepareTests(unittest.TestCase):
    """What ravager.prepare leaves out of the program and the other copies with a part the RESOURCE.GFF copy
    could not be given (the small portraits' own: test_ravportraits)."""
    PARTS = ["light_slot", ravportraits.SKIP, ravager.PICK_POINTER, ravarrows.SKIP,
             ravspells.SUNSTROKE_SKIP, ravager.KEYS_SKIP, menuwindow.SKIP]  # (the parts prepare looks for: all made)

    PEOPLE = ["tyr_feyrs", "elven_evenings", housegazit.SKIP]  # (those of the OBJEX.GFF copy)

    def skips(self, resource_parts, people=PEOPLE):
        """ravager.prepare with a RESOURCE.GFF copy that holds RESOURCE_PARTS (write_resources' answer) and an
        OBJEX.GFF copy that holds PEOPLE: the SKIP each of the other writers is then given."""
        from unittest.mock import patch
        from test_ravtransfer import _gff
        skips = {}

        def writer(name, answer=()):
            def write(game_dir, dest, skip=frozenset(), *rest):
                skips[name] = frozenset(skip)
                with open(dest, "wb") as f:
                    f.write(name.encode())
                return list(answer)
            return write
        with tempfile.TemporaryDirectory() as game_dir, tempfile.TemporaryDirectory() as dos, \
                patch.object(ravager, "write_regions", return_value=[]), patch.object(ravager, "write_pointer"), \
                patch.object(ravager, "write_resources", writer("resources", resource_parts)), \
                patch.object(ravager, "write_patched", writer("program")), \
                patch.object(ravager, "write_scripts", writer("scripts")), \
                patch.object(ravager, "write_objects", writer("objects", people)), recompiled():
            with open(os.path.join(game_dir, "RAVITEMS.GFF"), "wb") as f:  # (kept with the saves by an older Loader folder)
                f.write(_gff({("OJFF", 21010): b"x"}))
            self.assertIsNone(ravager.prepare(game_dir, dos, {}))
            self.assertTrue(os.path.exists(os.path.join(dos, "RAVITEMS.GFF")))
        return skips

    def test_no_people_no_scripts_for_them(self):
        """An OBJEX.GFF that has our numbers already (another mod's) gets no feyrs or elves, so the scripts that
        make them stay out too, and House Gazit's quest without Garzak's sheet (Codex's review of #1306)."""
        for missing in self.PEOPLE:
            made = self.skips(self.PARTS, [who for who in self.PEOPLE if who != missing])
            self.assertEqual(made["scripts"], {missing})

    def test_every_part_made_nothing_left_out(self):
        self.assertEqual(self.skips(self.PARTS), {"resources": frozenset(), "program": frozenset(),
                                                  "scripts": frozenset(), "objects": frozenset()})

    def test_no_pick_pointer_no_site_asking_for_it(self):
        """A RESOURCE.GFF copy without the pick pointer (resources_fixed's none: the boxed face it is made from
        not the GOG release's) leaves DSCLOG2's PP_POINTER out of the program: the pointer over someone the
        game's own face while a pick is ready, not a picture the copy does not hold."""
        made = self.skips([part for part in self.PARTS if part != ravager.PICK_POINTER])
        self.assertEqual(made["program"], {"pp_pointer"})
        self.assertIn("pp_pointer", {p.name for p in ravager.PATCHES})  # (the name the program's table has)

    def test_no_bigger_menu_none_of_its_patches(self):
        """A RESOURCE.GFF copy without the bigger game menu keeps the game's own, every button answering: the
        program's table of buttons, its frame and its corner stay the game's (Codex's review of #1604)."""
        made = self.skips([part for part in self.PARTS if part != menuwindow.SKIP])
        self.assertEqual(made["program"], gamepatch.MENU_PATCHES)
        self.assertEqual(gamepatch.MENU_PATCHES - {p.name for p in ravager.PATCHES}, {"menu_map_saves", "menu_map_exit"})
        # (the sequel's: question_left, which goes with RESTART's own jumps, so it stays)

    def test_no_sunstroke_record_no_sunstroke_patches(self):
        """A RESOURCE.GFF copy without Sunstroke's record of 2 rounds a level (its record not as the GOG release's)
        leaves the program's two Sunstroke patches out too: they hold a target for the record's time, and the
        game's own record says -9999. The game's Sunstroke whole, or the mod's whole."""
        made = self.skips([part for part in self.PARTS if part != ravspells.SUNSTROKE_SKIP])
        self.assertEqual(made["program"], set(ravspells.SUNSTROKE_PATCHES))
        self.assertLessEqual(set(ravspells.SUNSTROKE_PATCHES), {p.name for p in ravager.PATCHES})

    def test_sunstroke_whole_with_new_spells_unticked(self):
        """Sunstroke is the sequel's own spell, put right as a bug of the game's (GAME-BUGS.md): its record, its
        text and its two program patches stay with the New spells box unticked, which leaves out the new spells
        alone. Before, the box took the record and the text out and left the patches in."""
        skip = ravager.skipped({"new_spells": False})
        self.assertIn(ravspells.SKIP, skip)
        self.assertFalse(set(ravspells.SUNSTROKE_PATCHES) & skip)
        self.assertNotIn(ravspells.SUNSTROKE_SKIP, skip)

    def test_no_arrows_icons_no_arrows_objects(self):
        """A RESOURCE.GFF copy without the arrows buttons' icons (ravarrows.resource_chunks' none: no touch spell's
        icon to make one from) leaves the spell arrows' objects out of the OBJEX.GFF copy, as ravarrows.SKIP does:
        the Loader has DSCLOG2 show the buttons only with those objects there (ravarrows.objects_ready), so no
        button asks for an icon the copy does not hold."""
        made = self.skips([part for part in self.PARTS if part != ravarrows.SKIP])
        self.assertEqual(made["objects"], {ravarrows.SKIP})


@unittest.skipUnless(WOTR, "DSUN_WOTR: the player's Wake of the Ravager folder")
class GameFileTests(unittest.TestCase):
    def test_clenched_fist(self):
        from dsloader import art
        with open(os.path.join(WOTR, "OBJEX.GFF"), "rb") as f:
            data = f.read()
        own = gff.read_gff(data)
        objs = gff.read_gff(ravager.objects_fixed(data)[0])
        fist, sword = ravager.FIST_OBJECT, ravager.SWORD_OBJECT
        self.assertFalse(any(n == fist for _, n in own))
        self.assertEqual(ravager.fist_chunks(objs), {})
        self.assertEqual(objs["OJFF", sword], own["OJFF", sword])
        self.assertEqual(objs["BMP ", 3238], own["BMP ", 3238])
        self.assertEqual(struct.unpack_from("<H", objs["OJFF", fist], 12)[0], fist)
        creature, sheet = dataitems.records(objs["RDFF", fist])[0]
        self.assertEqual(creature.data[-16:].rstrip(b"\0"), b"Bigby's Fist")
        self.assertEqual(struct.unpack_from("<h", creature.data, 6)[0], -fist)
        self.assertEqual(sheet, dataitems.records(objs["RDFF", sword])[0][1])
        self.assertEqual(len(sheet.data), 0x48)
        self.assertEqual([sheet.data[i] for i in (0x24, 0x25, 0x28, 0x2B)], [2, 2, 5, 4])
        script = objs["SCMD", fist]
        self.assertEqual(script[:72], own["SCMD", 3238][:72])
        bmp = objs["BMP ", fist]
        self.assertEqual(bmp[4:6], own["BMP ", 3238][4:6])
        # The OJFF and all the walking, standing and attack commands use the
        # same foot point. Check the actual wrist, ignoring the blue sparks.
        anchor = struct.unpack_from("<hh", objs["OJFF", fist], 2)
        for at in range(72, len(script), 8):
            self.assertEqual(script[at:at + 5], own["SCMD", 3238][at:at + 5])
            self.assertEqual(tuple(script[at + 5:at + 7]), anchor)
        for i in range(11):
            w, h, rows = art.decode_frame(bmp, i)
            self.assertEqual((w // 2, h), anchor)
            body = [(x, y) for y, row in enumerate(rows) for x, pixel in enumerate(row)
                    if pixel is not None and pixel not in (28, 129, 240)]
            xs, ys = zip(*body)
            self.assertLessEqual(max(xs) - min(xs) + 1, 24)
            self.assertLessEqual(abs(min(xs) + max(xs) + 1 - 2 * anchor[0]), 2)
            self.assertIn(anchor[1] - max(ys) - 1, (0, 1, 2))
            self.assertEqual(sum(row.count(129) for row in rows), 4)  # two blue rays per spark

    def test_a_worn_neck_item_is_one_item(self):
        """What the game notes as an item is put on (7B99Ah), run with the Loader's item types: Ular's Collar and a ring get
        their power in +2 and keep their charges (the 3 the collar's DEX goes up by), and neither type stacks, so the
        word at +2 is no count to the box and the shops. With the game's own types the collar's charges are lost."""
        try:
            from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, x86_const as reg
        except ImportError:
            self.skipTest("needs unicorn")
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:
            exe = gamepatch.patched(f.read(), patches=ravager.PATCHES, size=ravager.WOTR_SIZE)
        with open(ravager.find_file(WOTR, ravager.OBJECTS_FILE), "rb") as f:
            data = f.read()
        def table(skip=frozenset()):
            return gff.read_gff(ravager.objects_fixed(data, skip)[0])[ravager.TYPES_CHUNK]
        code, ds, items, types, stack = 0x10000, 0x20000, 0x30000, 0x40000, 0x50000
        def put_on(kind, records):
            mu = Uc(UC_ARCH_X86, UC_MODE_16)
            mu.mem_map(0, 0x100000)
            mu.mem_write(code, bytes(exe[0x7B99A:0x7BA12]))
            mu.mem_write(ds + ravager.ITEMS_PTR, struct.pack("<HH", 0, items >> 4))
            mu.mem_write(ds + 0x19CD, struct.pack("<HH", 0, types >> 4))
            mu.mem_write(types, bytes(records))
            at = items + 5 * ravager.ITEM_SIZE
            mu.mem_write(at + 0x0A, struct.pack("<H", kind))
            mu.mem_write(at + 0x0E, struct.pack("<HH", 3, 0x141))
            mu.mem_write(stack + 0x100, struct.pack("<HHH", 0x500, code >> 4, 5))  # (the way back, the item)
            for r, v in ((reg.UC_X86_REG_CS, code >> 4), (reg.UC_X86_REG_DS, ds >> 4), (reg.UC_X86_REG_SS, stack >> 4),
                         (reg.UC_X86_REG_SP, 0x100)):
                mu.reg_write(r, v)
            mu.emu_start(code, code + 0x500, count=200)
            return struct.unpack("<H", mu.mem_read(at + 2, 2)) + struct.unpack("<HH", mu.mem_read(at + 0x0E, 4))
        ours = table()
        for kind in (ravager.NECK_TYPE, 45):
            with self.subTest(type=kind):
                self.assertFalse(ours[kind * ravager.TYPE_SIZE + ravager.TYPE_FLAGS] & ravager.STACKS)
                self.assertEqual(put_on(kind, ours), (0x141, 3, 0x141))
        self.assertEqual(put_on(ravager.NECK_TYPE, table({ravager.NECKS_SKIP}))[1], 0x141)

    def test_every_neck_and_metal_dagger_type_is_single(self):
        """The Loader's OBJEX.GFF: no object's copy of the neck's type or the Metal Dagger +1's stacks
        either, and darts still do."""
        with open(ravager.find_file(WOTR, ravager.OBJECTS_FILE), "rb") as f:
            out, done = ravager.objects_fixed(f.read())
        self.assertIn(ravager.NECKS_SKIP, done)
        found = set()
        chunks = gff.read_gff(out)
        for kind in ravager.SINGLE_TYPES:
            self.assertFalse(chunks[ravager.TYPES_CHUNK][kind * ravager.TYPE_SIZE + ravager.TYPE_FLAGS] & ravager.STACKS)
        for key, chunk in chunks.items():
            if key[0] != "RDFF":
                continue
            for r in dataitems.records(chunk)[0]:
                if r.kind == ravager.TYPE_KIND_RECORD and r.number in ravager.SINGLE_TYPES:
                    found.add(r.number)
                    self.assertFalse(r.data[ravager.TYPE_FLAGS] & ravager.STACKS, key)
        self.assertEqual(found, set(ravager.SINGLE_TYPES))
        self.assertTrue(chunks[ravager.TYPES_CHUNK][38 * ravager.TYPE_SIZE + ravager.TYPE_FLAGS] & ravager.STACKS)

    def test_sunstroke_record_with_new_spells_unticked(self):
        """On the game's files, the New spells box unticked: the copy's Sunstroke lasts 2 rounds a level, as the
        program's patches expect, and has Shattered Lands' description; none of the new spells is in it."""
        with open(ravager.find_file(WOTR, ravager.RESOURCE_FILE), "rb") as f:
            data = f.read()
        out, done = ravager.resources_fixed(data, ravager.skipped({"new_spells": False}))
        res = gff.read_gff(out)
        self.assertIn(ravspells.SUNSTROKE_SKIP, done)
        self.assertEqual(res[("DATA", ravspells.SUNSTROKE)][5:9], ravspells.SUNSTROKE_DURATION)
        self.assertEqual(res[("SPIN", ravspells.SUNSTROKE + ravspells.TEXT_BASE)],
                         ravspells.sunstroke(gff.read_gff(data))[("SPIN", ravspells.SUNSTROKE + ravspells.TEXT_BASE)])
        self.assertNotIn(("DATA", ravspells.GRACE), res)

    def test_no_pick_pointer_the_games_own_site(self):
        """On the game's files, with a RESOURCE.GFF whose boxed face (ICON 19107) is too small a picture for the
        purse (and no Shattered Lands to take a face from): the start goes on, the copy has no pick pointer, and
        the program's site that would ask for it (20586h) is the game's own."""
        from unittest.mock import patch
        find = ravager.find_file
        site = next(p for p in ravager.PATCHES if p.name == "pp_pointer")
        with open(find(WOTR, ravager.RESOURCE_FILE), "rb") as f:
            small = icons.with_chunks(f.read(), {("ICON", icons.RAV_LOOK_POINTER): icons.encode([[5] * 8] * 8)})

        def write(game_dir, dest, *rest):  # (the scripts' and the objects' copies: not this test's)
            with open(dest, "wb") as f:
                f.write(b"copy")
            return []
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as dos:
            other = os.path.join(tmp, ravager.RESOURCE_FILE)  # (outside the repository, gone with the test)
            with open(other, "wb") as f:
                f.write(small)
            with patch.object(ravager, "find_file", side_effect=lambda folder, name, *_, **__:
                              other if name == ravager.RESOURCE_FILE else find(folder, name)), \
                    patch.object(ravager, "write_regions", return_value=[]), patch.object(ravager, "write_pointer"), \
                    patch.object(ravager, "write_scripts", write), patch.object(ravager, "write_objects", write), \
                    recompiled():
                self.assertIsNone(ravager.prepare(WOTR, dos, {}))
            with open(os.path.join(dos, ravager.RESOURCE_COPY), "rb") as f:
                self.assertFalse(("ICON", icons.RAV_PICK_POINTER) in gff.read_gff(f.read()))
            with open(os.path.join(dos, ravager.PATCHED_EXE), "rb") as f:
                exe = f.read()
            self.assertEqual(exe[site.offset:site.offset + len(site.original)], site.original)
            for p in ravager.PATCHES:  # (every other site in, the purse's own among them)
                if p is not site:
                    self.assertEqual(exe[p.offset:p.offset + len(p.replacement)], p.replacement, p.name)

    def test_xp_table_fixed(self):
        """The sequel's XP table (DATA 1000, in hundreds) with DSCLOG2's XP_FIXES is tables.RAV_XP;
        the fixes are where they differ."""
        from dsloader import tables
        data = gff.read_gff(open(os.path.join(WOTR, ravager.RESOURCE_FILE), "rb").read())[("DATA", 1000)]
        asm = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos",
                                "dsclog2.asm")).read()
        fixes = {(int(r), int(i)): int(x) for r, i, x in re.findall(r"^\s+XP_FIX (\d+), (\d+), (\d+)", asm, re.M)}
        for row, name in enumerate(tables.ROWS):
            game = struct.unpack_from("<20H", data, row * 40)
            for index in range(20):
                self.assertEqual(fixes.get((row, index), game[index] * 100), tables.RAV_XP[name][index])
                self.assertEqual((row, index) in fixes, game[index] * 100 != tables.RAV_XP[name][index])

    def test_every_tall_item_icon_in_box_tall(self):
        """In the copy as built: every carried item's picture (an item record's object, of a type whose flags,
        +4, have no 20h: not scenery) taller than the box's 16 is in BOX_TALL, so the item box draws its small
        copy and the box's text keeps its three rows clear of INFO (Daaki, 2026-11-29)."""
        from dsloader import doccreatures
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(ravager.prepare(WOTR, d, {}))
            objs = gff.read_gff(open(os.path.join(d, ravager.OBJECTS_COPY), "rb").read())
        types = objs[ravager.TYPES_CHUNK]
        carried = set()
        for (kind, _), chunk in objs.items():
            if kind != "RDFF":
                continue
            try:
                recs, _ = dataitems.records(chunk)
            except (ValueError, IndexError, struct.error):
                continue
            for rec in recs:
                if rec.kind == dataitems.ITEM and len(rec.data) >= 0x0C:
                    t = struct.unpack_from("<H", rec.data, 0x0A)[0]
                    if (t + 1) * ravager.TYPE_SIZE <= len(types) and not types[t * ravager.TYPE_SIZE + 4] & 0x20:
                        carried.add((0x10000 - struct.unpack_from("<H", rec.data, 0)[0]) & 0xFFFF)
        self.assertIn(632, carried)  # (a quarterstaff: the check sees the game's items)
        tall = set()
        for number in carried:
            obj = objs.get(("OJFF", number))
            if obj is None or len(obj) < 0x0E:
                continue
            icon = struct.unpack_from("<H", obj, 0x0C)[0]
            if icon in ravager.BOX_TALL or ravager.BOX_SMALL <= icon < ravager.BOX_SMALL + len(ravager.BOX_TALL):
                continue
            picture = objs.get(("BMP ", icon))
            try:
                rows = doccreatures.rav_frame(picture, 0) if picture is not None else None
            except (ValueError, IndexError, struct.error):
                rows = None  # (not a picture the box could draw)
            if rows and len(rows) > 16:
                tall.add((number, icon, len(rows)))
        self.assertEqual(tall, set())

    def test_copy_made(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(ravager.prepare(WOTR, d, {}))
            exe = open(os.path.join(d, ravager.PATCHED_EXE), "rb").read()
            orig = open(os.path.join(WOTR, "DSUN.EXE"), "rb").read()
            for p in ravager.PATCHES:
                if p.name not in idle.PATCH_NAMES:  # (Dark Sun Recompiled's alone)
                    self.assertEqual(exe[p.offset:p.offset + len(p.replacement)], p.replacement, p.name)
            changed = sum(len(p.original) for p in ravager.PATCHES)
            self.assertEqual(sum(a != b for a, b in zip(exe, orig)) <= changed, True)
            res = gff.read_gff(open(os.path.join(d, ravager.RESOURCE_COPY), "rb").read())
            game = gff.read_gff(open(os.path.join(WOTR, ravager.RESOURCE_FILE), "rb").read())
            from dsloader import addlist, kitpages, lightslot, ravspells, rollstore, savepages, sounds, specieswindow, weaponpages
            objects = gff.read_gff(open(os.path.join(WOTR, ravager.OBJECTS_FILE), "rb").read())
            self.assertEqual(set(res.keys()), set(game.keys()) | set(kitpages.rav_chunks(game))  # (the kit pages,
                             | set(rollstore.rav_chunks(game))  # STORE and RECALL,
                             | set(weaponpages.rav_chunks(game, objects))  # the weapon window,
                             | set(specieswindow.rav_chunks(game))  # a ranger's species enemy window,
                             | set(ravspells.chunks(game))  # the new spells,
                             | set(savepages.rav_chunks(game))  # the save window's page buttons,
                             | set(menuwindow.rav_chunks(game))  # the bigger game menu,
                             | set(addlist.rav_chunks(game))  # the ADD list's card,
                             | set(lightslot.chunks(game))
                             | {("SPIN", 1000)}  # Turn Undead's description,
                             | {("ICON", icons.PICK_ICON)}  # the Pick Pockets button's purse,
                             | {("ICON", icons.RAV_PICK_POINTER)}  # the pointer while a pick is ready,
                             | {("ICON", 3050), ("ICON", 3051), ("ICON", 3052)}  # the spell arrows' buttons,
                             | {("ICON", 3053), ("ICON", 3054)}  # Shapeshift's two,
                             | set(sounds.rav_chunks()))  # the hiding's and the purse's sounds)
            from dsloader import wotrart
            purse = wotrart.decode_plnr(res[("ICON", icons.PICK_ICON)])
            self.assertEqual(purse, icons.rav_pick_icon(wotrart.decode_plnr(game[("ICON", icons.TURN_EARTH_ICON)])))
            changed_spells = {k[1] for k in game if k[0] == "DATA" and game[k] != res[k]}  # (the index chunks grow: GFFI)
            dodged = {k[1] for k in game if k[0] == "DATA" and k[1] < ravager.SPELL_COUNT
                      and len(game[k]) == ravager.SPELL_SIZE
                      and struct.unpack_from("<H", game[k], ravager.SPELL_FLAGS)[0] & 0x86}
            self.assertEqual(changed_spells, {s for s, _ in ravager.SPELL_FIXES.values()} | dodged
                             | {f[0] for f in ravager.RAV_SPELL_FIXES.values()}
                             | {k[1] for k in ravspells.sunstroke(game) if k[0] == "DATA"})  # (Sunstroke's time)
            gpl = gff.read_gff(open(os.path.join(d, ravager.SCRIPT_COPY), "rb").read())
            own = gff.read_gff(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
            fixed = {}
            for chunk, offset, original, replacement in ravscripts.SCRIPT_FIXES.values():
                key = ravscripts.script_key(chunk)
                script = bytearray(fixed.get(key, own[key]))
                self.assertEqual(bytes(script[offset:offset + len(original)]), original)
                script[offset:offset + len(original)] = replacement
                fixed[key] = bytes(script)
            from dsloader import scriptfixes
            for number in {r.script for r in ravscripts.SCRIPT_DETOURS} | {t[0] for t in ravscripts.TEXT_FIXES}:
                key = ("GPL ", number)
                fixed[key] = scriptfixes.repaired(number, fixed.get(key, own[key]), [
                    r for r in ravscripts.SCRIPT_DETOURS if r.script == number and r.what != ravscripts.NO_HINT] + ravscripts.text_repairs(number, own[key]),
                    ravscripts.SEQUEL_LONGEST)
            for r in ravscripts.MASTER_DETOURS:
                key = ("MAS ", r.script)
                fixed[key] = scriptfixes.repaired(r.script, own[key], [r], ravscripts.SEQUEL_LONGEST)
            from dsloader import festivals  # (three merchants' festival greetings)
            fixed.update(festivals.greeting_chunks(own, fixed, True, longest=ravscripts.SEQUEL_LONGEST))
            faces = {k for k in own if k[0] == "PORT"}  # (made smaller: ravportraits)
            from dsloader import tyrfeyrs  # (the feyrs in Tyr's streets: a script of our own too)
            fixed.update(tyrfeyrs.script_chunks({**own, **fixed}))
            from dsloader import elvenevenings  # (Shadow Square's evenings: eight more)
            fixed.update(elvenevenings.script_chunks(own, fixed, True))
            fixed.update(housegazit.script_chunks({**own, **fixed}, ravscripts.SEQUEL_LONGEST))  # (the last of ravscripts'))
            from dsloader import camp  # (the fire ring's menu)
            fixed.update(camp.script_chunks("wotr"))
            from dsloader import travel  # (the world map's roads)
            fixed.update(travel.script_chunks(own, fixed, True))
            from dsloader import gifts  # (a gift goes to another member's pack before it falls)
            from dsloader.gpl import load_scripts
            types = load_scripts(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())[1]
            fixed.update(gifts.script_chunks(own, fixed, types, True))
            ours = {housegazit.SCRIPT, camp.SCRIPT["wotr"], *(travel.number(road, True) for road in travel.WAKE_ROADS), tyrfeyrs.SCRIPT, *elvenevenings.scripts(elvenevenings.WAKE)}
            self.assertEqual(set(gpl), set(own) | {("GPL ", n) for n in ours})
            self.assertEqual({k for k in gpl if own.get(k) != gpl[k] and k[0] != "GFFI"}, set(fixed) | faces)
            for key, script in fixed.items():
                self.assertEqual(gpl[key], script, key)
            self.assertTrue(all(struct.unpack_from("<HH", gpl[k], struct.unpack_from("<I", gpl[k], 6)[0])
                                == (ravportraits.WIDTH, ravportraits.HEIGHT) for k in faces))
            objs = gff.read_gff(open(os.path.join(d, ravager.OBJECTS_COPY), "rb").read())
            own = gff.read_gff(open(os.path.join(WOTR, ravager.OBJECTS_FILE), "rb").read())
            types = objs[ravager.TYPES_CHUNK]
            mended = bytearray(ravager.diced_table(ravager.single_table(ravager.rated_table(ravager.materialled_table(ravager.ranged_table(ravager.weighted_table(
                own[ravager.TYPES_CHUNK])))))))  # (weighed, the lotulis's and double spear's dice the book's, neck items single, the darts 2 a round, the double spear's range 1, the club's, bow's and sling's
            # material SL's; the plain weapons' class lists SL's)
            for t, classes in ravager.SL_CLASSES.items():
                struct.pack_into("<H", mended, t * ravager.TYPE_SIZE + ravager.TYPE_CLASSES, classes)
            self.assertEqual(types[:len(own[ravager.TYPES_CHUNK])], bytes(mended))
            self.assertEqual(len(types), ravager.RAV_TYPE_COUNT * ravager.TYPE_SIZE)
            sheets = {k for k in own if k[0] == "RDFF" and any(
                r.kind == ravager.SHEET_KIND for r in dataitems.records(own[k])[0])}
            self.assertEqual(len(sheets), 352)  # (the monsters, each with a sheet: made 48h, zeros added)
            from dsloader import ravshine
            shine = {("BMP ", ravshine.icon_of(own, s.obj)) for s in ravshine.SHINE}  # (the still magic items' icons)
            bracers = ravager.bracers_objects(own, types, ())  # (the bracers the mod's Bracers of Defense; no SL folder: the shops' AC 9)
            self.assertTrue(bracers)
            weighed = {**bracers, **ravager.weighted_objects({**own, **bracers}, ranges=True, materials=True, rates=True, necks=True)}  # (the objects' copies of
            # their types, weighed as ALL 4)
            weighed = {**ravobjects.devourer_objects(own), **weighed}  # (the intellect devourers' class: DEVOURER_CLASS)
            sword = ravager.sword_fixed(own)  # (Mordenkainen's Sword's summons one attack a round: SWORD_ATTACKS)
            self.assertEqual(list(sword), [("RDFF", ravager.SWORD_OBJECT)])
            weighed = {**sword, **weighed}
            self.assertTrue(weighed)
            from dsloader import ravfigures
            figures = ravfigures.object_chunks(own)  # (the redrawn figures: their pictures and moved objects)
            self.assertTrue(figures)
            from dsloader import npcgear
            equipment = npcgear.object_chunks({**own, **figures}, wake=True)
            self.assertEqual(struct.unpack_from("<H", objs["OJFF", 200], 12)[0], 7472)
            self.assertTrue(equipment)
            figures.update(equipment)
            from dsloader import picturelimit
            for k, chunk in picturelimit.within(own, figures, True).items():  # (one of them too large for the sequel whole)
                self.assertEqual(objs[k], chunk, k)
            from dsloader import ravicons
            redrawn = {("BMP ", n) for n in ravicons.drawn() if ("BMP ", n) in own}  # (no Shattered Lands: no swaps)
            self.assertEqual(len(redrawn), 11)
            from dsloader import ravglow  # (the weak glints given a shine: no Shattered Lands, no colours matched)
            glints = set(ravglow.from_files({**own, **weighed, **{k: objs[k] for k in shine | redrawn}}, None, WOTR))
            self.assertTrue(glints)
            self.assertEqual({k for k in own if own[k] != objs[k] and k[0] != "GFFI"},
                             {ravager.TYPES_CHUNK} | sheets | shine | set(weighed) | redrawn | glints
                             | set(ravager.retyped_objects(own))  # (Dragonsbane metal, the Chameleon Gloves SL's)
                             | set(ravobjects.ioun_stone(own))  # (the Ioun Stone of movement +0 WIS +1)
                             | set(ravobjects.item_names(own))  # (the named items' names)
                             | set(ravobjects.mind_bar_bracelet(own))  # (the crypt's bracelet of Mind Bar)
                             | set(ravobjects.still_script(own))  # (the Lower Mines' animation with no step)
                             | set(ravobjects.stand_in_picture(own))  # (the Underdark cells' stand-in)
                             | set(ravobjects.cloud_mounds(own))  # (the mounds too large to be drawn)
                             | set(ravobjects.coin_heap_name(own))  # (the coins named Fountain)
                             | {("ALL ", 2)}  # Great Feyr, also in object 494, and the Skeleton Warrior
                             | set(ravobjects.item_prices(own))  # (the prices out of line)
                             | set(ravobjects.key_names(own))  # (each key its own name)
                             | {k for k in figures if k in own})  # (GFFI: the index)
            for name, copy in ravfigures.REGIONS.items():
                with open(os.path.join(d, copy), "rb") as f:
                    region = gff.read_gff(f.read())
                with open(os.path.join(WOTR, name), "rb") as f:
                    original = gff.read_gff(f.read())
                key = ("ETAB", int(name[3:6], 16))
                mended = {k for _, mend in ravobjects.REGION_MENDS.get(name, ()) for k in mend(original)}
                self.assertEqual({k for k in original if original[k] != region[k] and k[0] != "GFFI"}, {key} | mended)
                before = ravfigures.load()["files"].get(name, {}).get(key, original[key])
                changes = []
                for old, new in zip(struct.iter_unpack("<HHBBh", before), struct.iter_unpack("<HHBBh", region[key])):
                    if old != new:
                        x, y, height, flags, obj = old
                        self.assertEqual(new, (x, new[1], height, flags, obj))
                        changes.append((obj, x, y, new[1]))
                self.assertEqual(len(region[key]), len(before))
                expected = [move for region, _, moves in ravfigures.ASSEMBLIES if region == name for move in moves]
                self.assertCountEqual(changes, expected)
            ravager.write_regions(WOTR, d, {ravfigures.SKIP} | {fix for made in ravobjects.REGION_MENDS.values() for fix, _ in made})
            for copy in ravfigures.REGIONS.values():
                self.assertFalse(os.path.exists(os.path.join(d, copy)))
            for k, chunk in weighed.items():  # (every copy of a type now ALL 4's record of it)
                for r in dataitems.records(objs[k])[0]:
                    if r.kind == ravager.TYPE_KIND_RECORD and r.number < ravager.GAME_TYPES:
                        self.assertEqual(r.data, types[r.number * 15:(r.number + 1) * 15], (k, r.number))
            for k in sheets:
                if k[1] in {obj for change in npckits.WAKE for obj in change.objects}:
                    continue  # (their classes, specs, kits: test_npckits.py)
                if k[1] in {obj for rate in bookmoves.WAKE for obj in rate.objects}:
                    continue  # (their movement: test_bookmoves.py)
                was = {k: weighed.get(k, own[k])}
                was.update(housegazit.object_chunks(was))  # (Garzak, with a sheet of his own)
                old, new = dataitems.records(was[k])[0], dataitems.records(objs[k])[0]
                old = [ravobjects._coins_named(r) if r.kind == dataitems.ITEM else r for r in old]
                old = [r._replace(data=itemprices.repriced(r.data, itemprices.sequel_price(r.data))) if r.kind == dataitems.ITEM
                       and itemprices.sequel_price(r.data) is not None else r for r in old]
                old = [r._replace(data=ravobjects.key_named(ravobjects.named(r.data))) if r.kind == dataitems.ITEM else r for r in old]
                if k == ("RDFF", 494):
                    old[0] = old[0]._replace(data=old[0].data.replace(b"Greater Feyr", b"Great Feyr\0\0"))
                if k in {("RDFF", 406), ("RDFF", 407), ("RDFF", 548)}:
                    old[0] = old[0]._replace(data=old[0].data.replace(b"SkeletonWarrior", b"Skel. Warrior\0\0"))
                if k in {("RDFF", 231), ("RDFF", 232), ("RDFF", 233)}:
                    # The zero-XP copies have their own sheet numbers.
                    number = 107 if k[1] == 233 else 106
                    old[0] = old[0]._replace(data=old[0].data[:4] + struct.pack("<H", number) + old[0].data[6:])
                    data = bytearray(old[1].data)
                    struct.pack_into("<I", data, 4, 0)
                    struct.pack_into("<h", data, 14, -7115 if k[1] == 233 else -7114)
                    old[1] = old[1]._replace(number=number, data=bytes(data))
                self.assertEqual([r._replace(data=r.data[:ravager.GAME_SHEET_SIZE]) for r in new], old)
                self.assertEqual({len(r.data) for r in new if r.kind == ravager.SHEET_KIND}, {ravager.SHEET_SIZE})
                self.assertFalse(any(any(r.data[ravager.GAME_SHEET_SIZE:]) for r in new))

    def test_effects_kept_always_in(self):
        """Spells kept on the Effects screen: SL's two patches by name, in the program's copy whatever an
        older settings file says of their switch, which is gone (game.ALWAYS_ON)."""
        kept = [p for p in ravager.PATCHES if p.name in gamepatch.EFFECTS_KEPT]
        self.assertEqual({p.name for p in kept}, set(gamepatch.EFFECTS_KEPT))
        skip = ravager.skipped({"effects_kept": False})
        self.assertEqual(skip & set(gamepatch.EFFECTS_KEPT), frozenset())
        exe = gamepatch.patched(open(os.path.join(WOTR, "DSUN.EXE"), "rb").read(), skip, ravager.PATCHES,
                                ravager.WOTR_SIZE)
        for p in kept:
            self.assertEqual(exe[p.offset:p.offset + len(p.replacement)], p.replacement, p.name)

    def test_hp_best(self):
        """The better hit die: SL's patch by name at the sequel's roll, DSCLOG2's PROBE_HP_BEST (the
        Options tab's switch is DSCLOG2's RULES word, written by the Loader: no patch left out)."""
        p = next(p for p in ravager.PATCHES if p.name == "hp_best")
        self.assertEqual((p.offset, p.original, p.replacement), (0x95025, b"\x8b\xc8", bytes((0xCD, ravager.VEC_HP_BEST))))
        self.assertEqual(ravager.RULES_PORTED & game.RULE_HP_BEST, game.RULE_HP_BEST)
        self.assertNotIn("hp_best", ravager.skipped({"best_hit_die": False}))

    def test_script_fix_skipped(self):
        data = open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read()
        same, done = ravscripts.script_fixed(data, set(ravscripts.script_fix_names()) | {ravportraits.SKIP})
        self.assertEqual((same, done), (data, []))

    def test_script_fixes_decode(self):
        """Every fixed script still decodes whole and keeps its length unless a detour or a mended text
        lengthens it (test_script_detours_decode), each fix's replacement as long as what it replaces, and every jump in it lands on a command."""
        from dsloader import gpl
        data = open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read()
        fixed, _ = ravscripts.script_fixed(data)
        own, _ = gpl.load_scripts(data)
        scripts, types = gpl.load_scripts(fixed)
        for name, (chunk, offset, original, replacement) in ravscripts.SCRIPT_FIXES.items():
            with self.subTest(name):
                key = ravscripts.script_key(chunk)
                self.assertEqual(len(original), len(replacement))
                if key not in {("GPL ", n) for n in {r.script for r in ravscripts.SCRIPT_DETOURS + housegazit.DETOURS}
                               | {t[0] for t in ravscripts.TEXT_FIXES}}:
                    self.assertEqual(len(scripts[key]), len(own[key]))
                self.assertLessEqual(len(scripts[key]), ravscripts.SEQUEL_LONGEST)
                ops = gpl.decode(scripts[key], types)
                starts = {o.at for o in ops}
                for o in gpl.walk(ops):
                    if o.code in (0x3E, 0x3F, 0x64) and o.args[0][0] == "n":
                        self.assertIn(o.args[0][1], starts, f"{o.code:02X}h at {o.at:X}h")

    def test_script_detours_decode(self):
        """Every script a detour or a mended text lengthens decodes whole, no longer than the Loader's
        script buffer runs, and every jump in it lands on a command."""
        from dsloader import gpl
        data = open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read()
        fixed, done = ravscripts.script_fixed(data)
        self.assertTrue(set(ravscripts.script_fix_names()) <= set(done))
        scripts, types = gpl.load_scripts(fixed)
        for number in {r.script for r in ravscripts.SCRIPT_DETOURS} | {t[0] for t in ravscripts.TEXT_FIXES}:
            with self.subTest(number):
                code = scripts[("GPL ", number)]
                self.assertLessEqual(len(code), ravscripts.SEQUEL_LONGEST)
                ops = gpl.decode(code, types)
                starts = {o.at for o in ops}
                for o in gpl.walk(ops):
                    if o.code in (0x3E, 0x3F, 0x64) and o.args[0][0] == "n":
                        self.assertIn(o.args[0][1], starts, f"{o.code:02X}h at {o.at:X}h")

    def test_race_and_sex_read_from_the_character(self):
        """No script reads a race (41) or sex (42) straight off a creature any more: each through field 15,
        the character's own record, as the rest of the sequel's scripts do."""
        from dsloader import gpl
        data = open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read()
        def reads(scripts, types):
            got = {"own": 0, "through": 0}
            def look(x):
                if isinstance(x, gpl.Op):
                    look(x.args)
                elif isinstance(x, tuple) and len(x) == 3 and x[0] == "field" and x[2] and x[2][-1] in (41, 42):
                    got["own" if len(x[2]) == 1 else "through"] += x[2] in ([41], [42], [15, 41], [15, 42])
                elif isinstance(x, (list, tuple)):
                    for y in x:
                        look(y)
                elif isinstance(x, dict):
                    for y in x.values():
                        look(y)
            for code in scripts.values():
                look(gpl.decode(code, types))
            return got
        before = reads(*gpl.load_scripts(data))
        after = reads(*gpl.load_scripts(ravscripts.script_fixed(data)[0]))
        self.assertEqual(before["own"], len(ravscripts.RACE_SEX))
        self.assertEqual(after, {"own": 0, "through": before["through"] + len(ravscripts.RACE_SEX)})

    def test_kiril_and_the_ore_cars(self):
        from dsloader import gpl
        data = open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read()
        scripts, types = gpl.load_scripts(ravscripts.script_fixed(data)[0])
        code = scripts["GPL ", 116]
        replies = gpl.op_at(code, 0x33A, types).args[0]["replies"]
        exits = [r for r in replies if r["goto"] == ("n", 0x6EF)]
        self.assertEqual([r["if"] for r in exits], [("var", 142, 1), ("var", 142, 18)])
        for at, flag, value in ((0x327, 1, 1), (0x15A0, 1, 0), (0x15A5, 18, 1)):
            self.assertEqual(gpl.op_at(code, at, types).args, [("n", value), ("var", 14, flag)])
        for number in (76, 77, 78, 79, 81, 85):
            lines = list(gpl.strings(gpl.decode(scripts["GPL ", number], types)))
            self.assertNotRegex(" ".join(lines), r"(?i)\b(orecar|mine car)\b")
            self.assertIn("ore car", " ".join(lines))
            self.assertTrue(all(len(t.rstrip()) <= 48 for t in lines if t.startswith("  ") and "ore car" in t))

    def test_second_playthrough_corrections(self):
        from dsloader import gpl
        with open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb") as f:
            scripts, types = gpl.load_scripts(ravscripts.script_fixed(f.read())[0])
        for number, expected in ((209, " in her quarters"), (158, "if you have a specific"),
                                 (150, "supposed to get snake eggs"), (167, "east of the entry hall"),
                                 (148, "inside the big chest"), (325, "get it over with.'"),
                                 (96, "Leave the Underdark?"), (33, "It is magical. "),
                                 (50, "keep sharp. "), (248, "only for food. "),
                                 (248, "I'm sorry. "), (250, "not fawning. ")):
            with self.subTest(number, expected=expected):
                self.assertTrue(any(expected in t for op in gpl.decode(scripts["GPL ", number], types)
                                    for t in gpl.strings(op)))
        code = scripts["GPL ", 99]
        self.assertEqual([op.code for op in gpl.decode(code, types) if 0x6ED <= op.at < 0x70D], [94, 34, 34])

    def test_text_mended(self):
        """Each typo's command prints the mended words, and the typo is nowhere in it."""
        from dsloader import gpl
        data = open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read()
        own, _ = gpl.load_scripts(data)
        scripts, types = gpl.load_scripts(ravscripts.script_fixed(data)[0])
        for number, at, words, mended in ravscripts.TEXT_FIXES:
            with self.subTest(f"{number} {words}"):
                printed = "\n".join(t for o in gpl.decode(scripts[("GPL ", number)], types) for t in gpl.strings(o) if t)
                self.assertIn(mended, printed)
                if words not in mended:  # (a space added after it)
                    self.assertNotIn(words, printed)

    def test_the_tent_guards_have_a_face_when_they_speak_first(self):
        from dsloader import gpl
        scripts, types = gpl.load_scripts(ravscripts.script_fixed(
            open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())[0])
        ops = gpl.decode(scripts[("GPL ", 59)], types)
        start = next(o for o in ops if o.at == 0x311).args[0][1]
        detour = [o for o in ops if o.at >= start][:7]
        self.assertEqual([o.code for o in detour], [ravscripts.FACE, 0x18, 0x3E, ravscripts.FACE, 0x67, 0x41, 0x16])
        self.assertEqual(detour[2].args[0][1], detour[4].at)

    def test_vouchers_sold_327_at_most(self):
        """Each cashier caps the vouchers counted at 327 before the game's sums (its total, vouchers times
        100, stays a 16-bit number), and takes as many as it counted, not every one."""
        from dsloader import gpl
        fixed, _ = ravscripts.script_fixed(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        scripts, types = gpl.load_scripts(fixed)
        for number, at, take in ((143, 0xC54, 0xD5A), (144, 0xAE7, 0xC84)):
            with self.subTest(number):
                ops = gpl.decode(scripts[("GPL ", number)], types)
                by = {o.at: o for o in ops}
                self.assertEqual(by[at].code, 0x64)
                detour = [o for o in ops if o.at >= by[at].args[0][1]][:5]
                self.assertEqual([(o.code, o.args) for o in detour[:3]], [
                    (0x18, [("expr", [("var", 0x82, 0), ">", ("n", 327)])]), (0x3E, [("n", detour[3].at)]),
                    (0x16, [("n", 327), ("var", 2, 0)])])
                self.assertEqual(detour[3].code, 0x67)
                self.assertEqual(by[take].args[0], ("var", 0x82, 0))

    def test_silent_idle_handlers_take_no_click(self):
        """Ptar's idle handler ends after its switch, and the halfling with the box returns when the box is far:
        neither goes on, with nothing said, to a wait for a click (which held the party in Ptar's contest)."""
        from dsloader import gpl
        fixed, _ = ravscripts.script_fixed(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        scripts, types = gpl.load_scripts(fixed)
        ptar = {op.at: op for op in gpl.decode(scripts[("GPL ", 45)], types)}
        self.assertEqual((ptar[0x749].code, ptar[0x74A].code), (0x61, 0x31))  # the switch's end, the script's end
        box = {op.at: op for op in gpl.decode(scripts[("GPL ", 35)], types)}
        self.assertEqual((box[0x17B6].args, box[0x194E].code), ([("n", 0x194E)], 0x15))

    def test_ptar_key_is_taken_once(self):
        """What asks whether Ptar's key is gone reads the flag his picked pocket sets (131), and nothing
        reads 82 (never set) any more."""
        from dsloader import gpl
        fixed, _ = ravscripts.script_fixed(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        scripts, types = gpl.load_scripts(fixed)
        def flags(x):
            if isinstance(x, gpl.Op):
                yield from flags(x.args)
            elif isinstance(x, tuple) and len(x) == 3 and x[0] == "var" and x[1] == 0x8D:
                yield x[2]
            elif isinstance(x, (list, tuple)):
                for y in x:
                    yield from flags(y)
            elif isinstance(x, dict):
                for y in x.values():
                    yield from flags(y)
        read = {n: {f for f in flags(gpl.decode(scripts[("GPL ", n)], types))} for n in (29, 46, 47)}
        self.assertTrue(all(131 in f and 82 not in f for f in read.values()), read)

    def test_walkthrough_scripts(self):
        """The ranger's ambush warnings read the tracking roll's flag 70; Xarax's potions keep their hours in
        number 160, which no game script used, and nothing of 229, 197 or 218 reads 113 any more (the
        earth temple's GPL 200 still does); his batch flag is cleared before each order's batch question."""
        from dsloader import gpl
        data = open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read()
        own, _ = gpl.load_scripts(data)
        scripts, types = gpl.load_scripts(ravscripts.script_fixed(data)[0])
        def numbers(code, kinds):
            out = set()
            def look(x):
                if isinstance(x, gpl.Op):
                    look(x.args)
                elif isinstance(x, tuple) and len(x) == 3 and x[0] == "var" and x[1] in kinds:
                    out.add(x[2])
                elif isinstance(x, (list, tuple)):
                    for y in x:
                        look(y)
                elif isinstance(x, dict):
                    for y in x.values():
                        look(y)
            look(gpl.decode(code, types))
            return out
        for number, at in ((234, 0x2BA), (187, 0x12A0)):
            by = {o.at: o for o in gpl.decode(scripts[("GPL ", number)], types)}
            self.assertEqual((by[at].code, by[at].args), (0x18, [("var", 0x8D, 70)]))
        self.assertFalse(any(424 in numbers(code, (0x8D, 0x0D)) for code in scripts.values()))
        self.assertFalse(any(ravscripts.POTION_CLOCK_NUMBER in numbers(code, (0x87, 0x07)) for code in own.values()))
        for number, *_ in ravscripts.POTION_CLOCK:
            got = numbers(scripts[("GPL ", number)], (0x87, 0x07))
            self.assertIn(ravscripts.POTION_CLOCK_NUMBER, got)
            self.assertNotIn(113, got)
        self.assertIn(113, numbers(scripts[("GPL ", 200)], (0x87, 0x07)))
        ops = gpl.decode(scripts[("GPL ", 229)], types)
        by = {o.at: o for o in ops}
        detour = [o for o in ops if o.at >= by[0x1326].args[0][1]][:3]
        self.assertEqual([(o.code, o.args) for o in detour], [
            (0x16, [("n", 0), ("var", 0x0D, 506)]), (0x4F, [("n", 115), ("str", "A potion of ")]),
            (0x64, [("n", 0x1337)])])

    def test_thief_reads(self):
        """The story's writing a thief may read (the user's ask, 2026-11-30): the pay schedule (GPL 38) and Zydeko's
        shelf (GPL 220) each roll the character acting's read languages; the shelf's reward (number SHELF_READ, 500
        XP, a Stone Skin scroll by GPL 27's hand-over) once; every IF of theirs lands on an ELSE or an ENDIF."""
        from dsloader import gpl, scriptfixes
        data = open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read()
        own, types = gpl.load_scripts(data)
        scripts, _ = gpl.load_scripts(ravscripts.script_fixed(data)[0])
        for script, at, back in ((38, 0x5A4, 0x5AD), (220, 0x435, 0x43D)):
            with self.subTest(script=script):
                code = scripts[("GPL ", script)]
                start = int.from_bytes(code[at + 1:at + 3], "big")
                self.assertEqual(code[at], scriptfixes.JUMP)
                self.assertGreater(start, len(own[("GPL ", script)]))
                ops = gpl.decode(code[start:], types)
                by = {o.at + start: o for o in ops}
                rolls = [o.args[0][1][1][1] for o in ops if o.code == scriptfixes.TEST and isinstance(o.args[0], tuple)
                         and o.args[0][0] == "expr" and len(o.args[0][1]) == 3 and isinstance(o.args[0][1][1], tuple)
                         and o.args[0][1][1][0] == "op"]
                self.assertEqual([(r.code, r.args) for r in rolls],
                                 [(gpl.DO_ACTION, [("n", 3), scriptfixes.ACTOR, ("n", 7), ("n", 0)])])
                for o in ops:
                    if o.code == scriptfixes.IF:
                        self.assertIn(by[o.args[0][1]].code, (scriptfixes.ELSE, scriptfixes.ENDIF))
                # (another mend of the script may follow this one's)
                self.assertIn((scriptfixes.JUMP, [("n", back)]), [(o.code, o.args) for o in ops])
        pay = [(o.code, o.args) for o in gpl.decode(scripts[("GPL ", 38)], types)]  # (the INT roll after: a d20)
        self.assertIn((scriptfixes.TEST, [("expr", ["(", "(", ("op", gpl.Op(0, 0x52, [("n", 19)])), ")", "+", ("n", 1), ")",
                       "<=", "(", ("field", 0x8026, [29]), "-", ("n", ravscripts.PAY_INT_LESS), ")"])]),
                      [(c, [("expr", [x if not isinstance(x, tuple) or x[0] != "op" else ("op", gpl.Op(0, x[1].code, x[1].args))
                                      for x in a[0][1]])] if a and isinstance(a[0], tuple) and a[0][0] == "expr" else a)
                       for c, a in pay])
        self.assertEqual(ravscripts.PAY_INT_LESS, 16)
        shelf = gpl.decode(scripts[("GPL ", 220)], types)
        cmds = [(o.code, o.args) for o in shelf]
        self.assertIn((0x16, [("n", 1), ("var", 7, ravscripts.SHELF_READ)]), cmds)
        self.assertIn((0x21, [scriptfixes.ACTOR, ("n", 500)]), cmds)
        self.assertIn((0x14, [("n", 491), ("n", 27)]), cmds)
        self.assertTrue(any(o.code == 0x16 and isinstance(o.args[0], tuple) and o.args[0][0] == "op"
                            and o.args[0][1].args == [("n", -ravscripts.STONE_SKIN_SCROLL)] for o in shelf))
        used = set()
        def look(x):
            if isinstance(x, tuple) and x and x[0] == "var" and x[1] in (7, 135):
                used.add(x[2])
            elif isinstance(x, gpl.Op):
                look(x.args)
            elif isinstance(x, (list, tuple)):
                for y in x:
                    look(y)
            elif isinstance(x, dict):
                for y in x.values():
                    look(y)
        for code in own.values():
            for o in gpl.decode(code, types):
                look(o.args)
        self.assertNotIn(ravscripts.SHELF_READ, used)  # (no script of the game's own uses the number)
        from dsloader import ravlog
        self.assertNotIn(ravlog.CERAMICS_PAID, used)  # (the transferred party's ceramics paid: nor this one)

    def test_chest_disarm(self):
        """The Sorrows' chests (GPL 325) check for and disarm a trap with find/remove traps, as Shattered Lands'
        do: no pick pockets roll left in the script."""
        from dsloader import gpl
        data = open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read()
        def rolls(blob):
            scripts, types = gpl.load_scripts(blob)
            return sorted(c.what for c in gpl.checks({k: v for k, v in scripts.items() if k == ("GPL ", 325)}, types))
        self.assertEqual(rolls(data), ["find/remove traps", "pick pockets"])
        self.assertEqual(rolls(ravscripts.script_fixed(data)[0]), ["find/remove traps"] * 2)

    def test_healer_waits(self):
        """The Alliance's healer (GPL 182) waits at her font until the party comes: her count of the game's loop, which sent her
        back within a second, is jumped over, to the ELSE its IF goes on to."""
        from dsloader import gpl
        data = open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read()
        def wait(blob):
            scripts, types = gpl.load_scripts(blob)
            code = scripts[("GPL ", 182)]
            self.assertEqual(gpl.op_at(code, 0x72, types).args, [("n", 0x85)])
            self.assertEqual(gpl.op_at(code, 0x85, types).code, 63)
            return gpl.op_at(code, 0x75, types)
        was, now = wait(data), wait(ravscripts.script_fixed(data)[0])
        self.assertEqual((was.code, was.args), (6, [("var", 135, 30)]))
        self.assertEqual((now.code, now.args), (100, [("n", 0x85)]))

    def test_craft_clocks(self):
        """Kell's and Elovan's crafts count their hours in numbers 161 and 162, which no game script used; the
        mines' cart (60) and lift (70) keep theirs, and nothing of the crafts' scripts reads 60 or 70 any more."""
        from dsloader import gpl
        data = open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read()
        own, _ = gpl.load_scripts(data)
        scripts, types = gpl.load_scripts(ravscripts.script_fixed(data)[0])
        def numbers(code):
            out = set()
            def look(x):
                if isinstance(x, gpl.Op):
                    look(x.args)
                elif isinstance(x, tuple) and len(x) == 3 and x[0] == "var" and x[1] in (0x87, 0x07):
                    out.add(x[2])
                elif isinstance(x, (list, tuple)):
                    for y in x:
                        look(y)
                elif isinstance(x, dict):
                    for y in x.values():
                        look(y)
            look(gpl.decode(code, types))
            return out
        for old, (new, crafts) in ravscripts.CRAFT_CLOCKS.items():
            self.assertFalse(any(new in numbers(code) for code in own.values()))
            for number, *_ in crafts:
                got = numbers(scripts[("GPL ", number)])
                self.assertIn(new, got)
                self.assertNotIn(old, got)
        self.assertIn(60, numbers(scripts[("GPL ", 81)]))
        self.assertIn(70, numbers(scripts[("GPL ", 96)]))

    def test_playtest_beyond_tyr(self):
        """The playtest of 2026-12-28: the Verini temple's ring rests eight hours (it asked for 0, so the clock its crafts
        go by stood still), Dmitri's jungle questions, Cleave, Xarax's orders and Utella's pay each as mended."""
        from dsloader import gpl
        data = open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read()
        own, _ = gpl.load_scripts(data)
        fixed, done = ravscripts.script_fixed(data)
        scripts, _ = gpl.load_scripts(fixed)
        asked = {0: bytes.fromhex("228f0489278f008f00"), 8: bytes.fromhex("228f0489278f088f00")}
        self.assertEqual(own[("GPL ", 218)].count(asked[0]), 2)
        self.assertEqual([scripts[("GPL ", 218)].count(asked[h]) for h in (0, 8)], [0, 2])
        for name, script, now in (("dmitri_jungle_questions", 34, "168f008e0a168f018e0f"),
                                  ("cleave_by_the_bed", 31, "09910094"),
                                  ("xarax_order_afresh", 229, "168f008e114f00738100"),
                                  ("utella_paid", 72, "0ce28703d38bffffffffe1"),
                                  ("utella_keeps_the_tapestry", 72, "168f008e00168f008e0f168f008e10")):
            self.assertIn(name, done)
            counts = [chunks[("GPL ", script)].count(bytes.fromhex(now)) for chunks in (own, scripts)]
            self.assertEqual(counts[1], counts[0] + 1, name)

    def test_house_gazit(self):
        """House Gazit's psurlons (Tyr), a quest SSI wrote and switched off: Tyr's master places Bohumir on the road and
        watches him with his own call (GPL 146 at 7A0h), all three ways to say yes set the quest's step, Acar's thanks
        stay for a party that beat them and left. Without the fixes nothing sets the step to 1. (The quest's second half:
        test_housegazit.py; left out here.)"""
        from dsloader import gpl
        data = open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read()
        own, _ = gpl.load_scripts(data)
        fixed, done = ravscripts.script_fixed(data, skip={housegazit.SKIP})
        scripts, types = gpl.load_scripts(fixed)
        starts = gpl.encode_op((0x16, [("n", 1), ("var", 7, ravscripts.GAZIT_STEP)]))
        places = lambda chunks: {k: code.count(starts) for k, code in chunks.items() if starts in code}
        self.assertEqual(places(own), {})
        self.assertEqual(places(scripts), {("GPL ", 146): 2, ("GPL ", 134): 1})
        self.assertEqual(sum("gazit" in name for name in done), 8)
        ops = gpl.decode(scripts[("MAS ", 50)], types)
        call = [op.args for op in ops if op.code in (0x5E, 0x1B, 0x6E) and ("n", -121) in op.args]
        self.assertEqual(call[-6:], [[("n", n) for n in numbers] for road in ravscripts.GAZIT_ROADS.values() for numbers in (
            (-121, 50, *road, 0), (0x7A0, 146, -121, 3), (0x7A0, 146, -121))])
        self.assertEqual(scripts[("GPL ", 146)][0x7A0], ravscripts.scriptfixes.JUMP)
        for number in (128, 134, 137, 146):
            gpl.decode(scripts[("GPL ", number)], types)  # (all of each still reads as commands)

    def test_game_clock_timers(self):
        """The volcano's countdown, its escape and the earth temple's hours count the game clock (89h 29h), not a
        handler's runs: no script of the copy adds one to the volcano's long 12 any more, the detours read the clock
        and longs 18 and 19 (which no game script uses), and the limits, crafts and Romila's time are the new
        ones; with the fixes skipped, the game's own."""
        from dsloader import gpl
        data = open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read()
        own, _ = gpl.load_scripts(data)
        scripts, types = gpl.load_scripts(ravscripts.script_fixed(data)[0])

        def walked(code):
            out = []
            def look(x):
                if isinstance(x, gpl.Op):
                    out.append(x)
                    look(x.args)
                elif isinstance(x, (list, tuple)):
                    for y in x:
                        look(y)
                elif isinstance(x, dict):
                    for y in x.values():
                        look(y)
            look(gpl.decode(code, types))
            return out

        def uses(code, var):
            return str(var) in str([op.args for op in walked(code)])
        for long in (ravscripts.VOLCANO_LAST, ravscripts.TEMPLE_HOUR):
            self.assertFalse(any(uses(code, ("var", 138, long)) for code in own.values()))
        incs = [op for op in walked(scripts[("GPL ", 200)]) if op.code == 0x07]
        self.assertEqual(incs, [])
        self.assertTrue(uses(scripts[("GPL ", 200)], ("var", 10, ravscripts.VOLCANO_LAST)))
        self.assertTrue(uses(scripts[("GPL ", 197)], ("var", 10, ravscripts.TEMPLE_HOUR)))
        numbers = lambda n: {a[1] for op in walked(scripts[("GPL ", n)]) for a in op.args
                             if isinstance(a, tuple) and len(a) == 2 and a[0] == "n"}
        for limit in ravscripts.VOLCANO_LIMITS:
            self.assertIn(limit, numbers(200))
        for limit in ravscripts.ESCAPE_LIMITS:
            self.assertIn(limit, numbers(188))
        self.assertNotIn(55000, numbers(200))
        self.assertNotIn(15000, numbers(188))
        text = str([op.args for op in walked(scripts[("GPL ", 162)])])
        self.assertIn(f"('n', {ravscripts.ROMILA_MINUTES}), '*', ('n', 60)", text)
        for n in (221, 225, 229, 230):
            self.assertNotIn("('n', 24)", str([op.args for op in walked(scripts[("GPL ", n)])
                                                if op.code in (0x16,)]), n)
        rest = str([op.args for op in walked(scripts[("GPL ", 218)]) if op.code == 0x7B])
        self.assertNotIn("('n', 8)", rest)
        skipped = ravscripts.script_fixed(data, skip=frozenset(ravscripts.script_fix_names()))[0]
        self.assertEqual(gpl.load_scripts(skipped)[0][("GPL ", 200)], own[("GPL ", 200)])

    def test_alliance_stairs(self):
        """The Alliance's copy (RGN0332.GFF) has the drawn steps of its two staircases as floor and nothing else of its walk
        map changed; each step touching the hall's floor, corners too, is in the walk-in box at the foot, whose script
        sends the party back to the hall after a No."""
        import tempfile
        from dsloader import gpl, ravobjects, ravscripts
        key = "GMAP", ravobjects.ALLIANCE_AREA
        with open(os.path.join(WOTR, ravobjects.ALLIANCE), "rb") as f:
            own = gff.read_gff(f.read())[key]
        with tempfile.TemporaryDirectory() as d:
            ravager.write_regions(WOTR, d)
            with open(os.path.join(d, "RGN0332.GFF"), "rb") as f:
                grid = gff.read_gff(f.read())[key]
        steps = {(i % 128, i // 128) for i in range(len(own)) if own[i] != grid[i]}
        self.assertEqual(len(steps), 2 * len(ravobjects.STAIRS_STEPS))
        with open(os.path.join(WOTR, "GPLDATA.GFF"), "rb") as f:
            scripts, types = gpl.load_scripts(ravscripts.script_fixed(f.read())[0])
        boxes = [tuple(v for _, v in op.args[:4]) for op in gpl.walk(gpl.decode(scripts[("MAS ", 51)], types))
                 if op.code == 0x6A and op.args[4][1] == 4287]
        self.assertEqual(sorted(boxes), [(2, 46, 4, 3), (66, 46, 4, 3)])
        inside = {(x, y) for left, top, w, h in boxes for x in range(left, left + w) for y in range(top, top + h)}
        for x, y in steps - inside:
            near = {(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
            self.assertFalse([(a, b) for a, b in near - steps if not grid[b * 128 + a]], (x, y))
        self.assertIn(bytes.fromhex("3ce28921dd0040e1d10007002d8926"), scripts[("GPL ", 163)])

    def test_sorrows_bags(self):
        """The Sorrows' copy (RGN0452.GFF) differs from the game's region only in its entity table, where its three
        maze bags on the ground (3229) are the 30-coin money bag (910) and nothing else moved; the maze keeps its
        3229; with the mend skipped, no copy. DSCLOG2 opens the copy (its copies table names it)."""
        import tempfile
        from dsloader import ravobjects
        with open(os.path.join(WOTR, ravobjects.SORROWS), "rb") as f:
            own = gff.read_gff(f.read())
        with tempfile.TemporaryDirectory() as d:
            ravager.write_regions(WOTR, d)
            with open(os.path.join(d, ravobjects.SORROWS_COPY), "rb") as f:
                copy = gff.read_gff(f.read())
            walk = "GMAP", ravobjects.SORROWS_AREA
            self.assertEqual({k for k in own if own[k] != copy[k] and k[0] != "GFFI"}, {ravobjects.SORROWS_TABLE, walk})
            heap = {(i // 128, i % 128): (a, b) for i, (a, b) in enumerate(zip(own[walk], copy[walk])) if a != b}
            self.assertEqual(heap, {(row, col): (0xC0, 0x40) for row in (83, 84) for col in range(110, 115)})
            old = list(struct.iter_unpack("<HHBBh", own[ravobjects.SORROWS_TABLE]))
            new = list(struct.iter_unpack("<HHBBh", copy[ravobjects.SORROWS_TABLE]))
            changed = [(a, b) for a, b in zip(old, new) if a != b]
            self.assertEqual(len(old), len(new))
            self.assertEqual(len(changed), 3)
            self.assertTrue(all(a[4] == ravobjects.MAZE_BAG and b == a[:4] + (ravobjects.COIN_BAG,) for a, b in changed))
            ravager.write_regions(WOTR, d, {ravobjects.SORROWS_BAGS_FIX, ravobjects.HEAP_SIGHT_FIX})
            self.assertFalse(os.path.exists(os.path.join(d, ravobjects.SORROWS_COPY)))
        with open(os.path.join(WOTR, "RGN03C.GFF"), "rb") as f:
            maze = gff.read_gff(f.read())[("ETAB", 0x3C)]
        self.assertIn(ravobjects.MAZE_BAG, [e[4] for e in struct.iter_unpack("<HHBBh", maze)])
        asm = open(os.path.join(os.path.dirname(__file__), "..", "dos", "dsclog2.asm")).read()
        self.assertIn("db 10, '%s'" % ravobjects.SORROWS, asm)
        self.assertIn("'D:\\%s'" % ravobjects.SORROWS_COPY, asm)

    def test_free_action_potion(self):
        """Xarax's potion of free action (31922) is in the copy of OBJEX.GFF: a Potion of the Cure Serious
        Wounds potion's type and picture with Free Action's power."""
        data = open(os.path.join(WOTR, ravager.OBJECTS_FILE), "rb").read()
        self.assertNotIn(("RDFF", ravobjects.FREE_ACTION_POTION), gff.read_gff(data))
        copy, done = ravager.objects_fixed(data)
        self.assertIn(ravobjects.FREE_ACTION_POTION_FIX, done)
        chunks = gff.read_gff(copy)
        item = dataitems.records(chunks[("RDFF", ravobjects.FREE_ACTION_POTION)])[0][0].data
        template = dataitems.records(chunks[("RDFF", ravobjects.POTION_TEMPLATE)])[0][0].data
        self.assertEqual(struct.unpack_from("<hH", item, 0), (-ravobjects.FREE_ACTION_POTION, 176))
        self.assertEqual(struct.unpack_from("<H", item, 0x10)[0], 176)
        self.assertEqual(item[0x0A:0x10] + item[0x12:], template[0x0A:0x10] + template[0x12:])
        self.assertEqual(chunks[("OJFF", ravobjects.FREE_ACTION_POTION)], chunks[("OJFF", ravobjects.POTION_TEMPLATE)])
        self.assertNotIn(ravobjects.FREE_ACTION_POTION_FIX, ravager.objects_fixed(data, {ravobjects.FREE_ACTION_POTION_FIX})[1])

    def test_crystal_rod_picture(self):
        """The crystal rod (30046) has an item record and no picture in the game; the copy gives it the rod's."""
        data = open(os.path.join(WOTR, ravager.OBJECTS_FILE), "rb").read()
        game_chunks = gff.read_gff(data)
        self.assertIn(("RDFF", ravobjects.CRYSTAL_ROD), game_chunks)
        self.assertNotIn(("OJFF", ravobjects.CRYSTAL_ROD), game_chunks)
        copy, done = ravager.objects_fixed(data)
        self.assertIn(ravobjects.CRYSTAL_ROD_FIX, done)
        chunks = gff.read_gff(copy)
        self.assertEqual(chunks[("OJFF", ravobjects.CRYSTAL_ROD)], game_chunks[("OJFF", ravobjects.ROD_PICTURE)])

    def test_pictureless_items(self):
        """The Metal Dagger +1 and +2, Darts +1 and Net +1 have item records and no picture in the game; the copy
        gives each an OJFF of its own showing a picture of its own (the net's redrawn), and none is shared."""
        data = open(os.path.join(WOTR, ravager.OBJECTS_FILE), "rb").read()
        game_chunks = gff.read_gff(data)
        copy, done = ravager.objects_fixed(data)
        self.assertIn(ravobjects.PICTURELESS_FIX, done)
        chunks = gff.read_gff(copy)
        for obj, (picture, look) in ravobjects.PICTURELESS.items():
            self.assertIn(("RDFF", obj), game_chunks)
            self.assertNotIn(("OJFF", obj), game_chunks)
            self.assertNotIn(("BMP ", picture), game_chunks)
            self.assertEqual(struct.unpack_from("<H", chunks[("OJFF", obj)], icons.OJFF_ICON)[0], picture)
            self.assertIn(("BMP ", picture), chunks)
        self.assertEqual(sequelicons.decode(chunks[("BMP ", 3993)]), ravicons.drawn()[3993])
        self.assertNotIn(ravobjects.PICTURELESS_FIX, ravager.objects_fixed(data, {ravobjects.PICTURELESS_FIX})[1])

    def test_ioun_stone(self):
        """The second Ioun Stone (30012) is movement +0 in the game, which changes nothing; the copy makes it WIS +1
        at the other stone's price, and the other (CON +1) is left as it is."""
        data = open(os.path.join(WOTR, ravager.OBJECTS_FILE), "rb").read()
        game_chunks = gff.read_gff(data)
        copy, done = ravager.objects_fixed(data)
        self.assertIn(ravobjects.IOUN_STONE_FIX, done)
        chunks = gff.read_gff(copy)
        def item(cs, obj):
            return next(r.data for r in dataitems.records(cs[("RDFF", obj)])[0] if r.kind == dataitems.ITEM)
        old, new = item(game_chunks, ravobjects.IOUN_STONE), item(chunks, ravobjects.IOUN_STONE)
        self.assertEqual(struct.unpack_from("<hH", old, 0x0E), (0, ravobjects.IOUN_MOVE))
        self.assertEqual(struct.unpack_from("<hH", new, 0x0E), (1, ravobjects.IOUN_WIS))
        self.assertEqual(struct.unpack_from("<H", new, 2)[0], ravobjects.IOUN_WIS)
        twin = item(chunks, ravobjects.IOUN_TWIN)
        self.assertEqual(twin, item(game_chunks, ravobjects.IOUN_TWIN))
        self.assertEqual(new[6:8], twin[6:8])
        self.assertEqual(ravobjects.ioun_record(new), new)  # (once only)
        self.assertNotIn(ravobjects.IOUN_STONE_FIX, ravager.objects_fixed(data, {ravobjects.IOUN_STONE_FIX})[1])

    def test_item_names(self):
        """The sequel's items of a power of their own named (the user's, 2026-11-30): each of RAV_NAMED's objects
        in the copy has its name's number, ITEM_NAMES holds the names last, after the keepsakes' room."""
        data = open(os.path.join(WOTR, ravager.OBJECTS_FILE), "rb").read()
        copy, done = ravager.objects_fixed(data)
        self.assertIn(ravobjects.NAMES_FIX, done)
        chunks = gff.read_gff(copy)
        for obj, text in ravager.RAV_NAMED.items():
            rec = next(r.data for r in dataitems.records(chunks[("RDFF", obj)])[0] if r.kind == dataitems.ITEM)
            self.assertEqual(struct.unpack_from("<H", rec, 0x14)[0], ravager.rav_name(text), obj)
        for obj, data in ((key[1], data) for key, data in chunks.items() if key[0] == "RDFF"):  # (a wearer's too)
            for r in dataitems.records(data)[0]:
                if r.kind == dataitems.ITEM and struct.unpack_from("<h", r.data)[0] == -823:
                    self.assertEqual(r.data[0x14], 71, obj)  # (the scale legs' name: Scale Armor)
        table = ravager.item_names([b"Keep%d" % i for i in range(200)])
        for text in ravager.RAV_NAMES:
            self.assertLessEqual(len(text), ravager.NAME_KEPT - 1, text)
            at = (ravager.rav_name(text) - ravager.NAMES_GAME) * ravager.NAME_KEPT
            self.assertEqual(table[at:at + ravager.NAME_KEPT].rstrip(b"\0"), text)
        self.assertEqual(ravager.RAV_NAMES_FIRST + len(ravager.RAV_NAMES), 415)
        self.assertEqual(table[160 * 16:161 * 16], bytes(16))  # saved overflow name 416

    def test_item_name_slips(self):
        """The item list's own slips mended, in place: every other name as it was."""
        data = open(os.path.join(WOTR, "RESOURCE.GFF"), "rb").read()
        old = gff.read_gff(data)["TEXT", 1000]
        copy, done = ravager.resources_fixed(data)
        self.assertIn(ravager.ITEM_SLIPS, done)
        new = gff.read_gff(copy)["TEXT", 1000]
        keys = {(was, name) for was, name, _ in ravager.KEY_NAMES.values()}
        self.assertEqual({(a, b) for a, b in zip(old.splitlines(), new.splitlines(), strict=True) if a != b} - keys,
                         {(b"Mine car", b"Ore car "), (b"StalkerCloak", b"Stalker Cloak"), (b"Garvinalia", b"Gavinalia")})
        copy, done = ravager.resources_fixed(data, {ravager.ITEM_SLIPS, ravager.KEYS_SKIP})
        self.assertNotIn(ravager.ITEM_SLIPS, done)
        self.assertEqual(gff.read_gff(copy)["TEXT", 1000], old)

    def test_font_raises_only_the_dead(self):
        """The Veiled Alliance's healing font (GPL 165) casts Raise Dead only on a dead drinker (field 22, 7); what
        follows, the cures and Heal, is for everyone."""
        from dsloader import gpl as gplmod, scriptfixes
        scripts, types = gplmod.load_scripts(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        old = scripts["GPL ", 165]
        fixed = scriptfixes.repaired(165, old, [r for r in ravscripts.SCRIPT_DETOURS if r.script == 165 and r.what != "cup_to_the_pack"],
                                     ravscripts.SEQUEL_LONGEST)
        ops = {o.at: o for o in gplmod.decode(fixed, types)}
        added = [o for at, o in sorted(ops.items()) if at > len(old)]
        self.assertEqual([o.code for o in added], [0x18, 0x3E, 0x22, 0x67, 0x64])
        self.assertEqual(added[0].args, [("expr", [("field", 0x802C, [22]), "==", ("n", 7)])])
        self.assertEqual(added[1].args, [("n", added[3].at)])
        self.assertEqual(added[2].args[-1], ("n", 11120203))
        self.assertEqual(added[4].args, [("n", 0x468)])
        self.assertEqual((ops[0x45C].code, ops[0x468].code), (0x64, 0x22))

    def test_arslan_waits_for_the_party(self):
        """Arslan leads the party to the Veiled Alliance (GPL 147): his wait's start (long number 3) is cleared as each leg
        starts, and a party more than 15 squares behind has the same five minutes, not a walk home at once."""
        from dsloader import gpl as gplmod, scriptfixes
        scripts, types = gplmod.load_scripts(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        cleared = (0x16, [("n", 0), ("var", 10, 3)])
        for number, legs in ((131, {0x1531: 1}), (132, {0x366: 1}), (147, {0x16: 2, 0x27: 3})):
            old = scripts["GPL ", number]
            fixed = scriptfixes.repaired(number, old, [r for r in ravscripts.SCRIPT_DETOURS if r.script == number],
                                         ravscripts.SEQUEL_LONGEST)
            ops = {o.at: o for o in gplmod.decode(fixed, types)}
            for at, state in legs.items():
                self.assertEqual(ops[at].code, scriptfixes.JUMP)
                run = [ops[k] for k in sorted(ops) if k >= ops[at].args[0][1]][:3]
                self.assertEqual((run[0].code, run[0].args), (0x16, [("n", state), ("var", 7, 26)]))
                self.assertEqual((run[1].code, run[1].args), cleared)
                self.assertEqual((run[2].code, run[2].args), (scriptfixes.JUMP, [("n", at + 5)]))
        self.assertEqual(ops[0x112].code, scriptfixes.JUMP)
        added = [ops[k] for k in sorted(ops) if k >= ops[0x112].args[0][1]]
        self.assertEqual([o.code for o in added], [0x18, 0x3E, 0x18, 0x3E, 0x16, 0x67, 0x18, 0x3E, 0x09, 0x3C, 0x31,
                                                   0x67, 0x67, 0x16, 0x64])
        for test, end in ((1, 12), (3, 5), (7, 11)):  # (each IF to its own ENDIF)
            self.assertEqual(added[test].args, [("n", added[end].at)])
        self.assertEqual(added[-2].args, [("n", 255), ("var", 7, 26)])
        self.assertEqual(added[-1].args, [("n", 0x117)])

    def test_headquarters_assault_ends(self):
        """The assault on the headquarters goes on when a fight ends (GPL 162 at 29Dh). A Draxan killed with no fight on
        sets a watch on the leader, whose script calls that once it is owed; the stairs (GPL 163) do the same first."""
        from dsloader import gpl as gplmod, scriptfixes
        scripts, types = gplmod.load_scripts(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        over = (0x14, [("n", 0x29D), ("n", 162)])
        for number, at in ((162, 0x20E), (163, 0x10CA)):
            old = scripts["GPL ", number]
            fixed = scriptfixes.repaired(number, old, [r for r in ravscripts.SCRIPT_DETOURS if r.script == number],
                                         ravscripts.SEQUEL_LONGEST)
            ops = [o for o in sorted(gplmod.decode(fixed, types), key=lambda o: o.at)]
            places = {o.at for o in ops}
            jump = next(o for o in ops if o.at == at)
            self.assertEqual(jump.code, scriptfixes.JUMP)
            added = [o for o in ops if o.at >= jump.args[0][1]]
            # (stages 1, 4 and 5, the last fight, and nobody left at all: each leaves the script after it)
            calls = [i for i, o in enumerate(added) if (o.code, o.args) == over]
            self.assertEqual(len(calls), 5)
            self.assertTrue(all(added[i + 1].code == scriptfixes.EXIT for i in calls))
            for o in added:
                if o.code in (scriptfixes.IF, scriptfixes.JUMP):
                    self.assertIn(o.args[0][1], places)
            watches = [o for o in added if o.code == scriptfixes.SIGHT]
            self.assertEqual(len(watches), 1 if number == 162 else 0)
            # (stage 1's Draxans are of two sorts, GPL 183's 201 and 205 or its 208, 211 and 213: none may be left)
            first = next(i for i, o in enumerate(added) if o.code == scriptfixes.TEST
                         and o.args[0][1] == [("var", 135, 32), "==", ("n", 1)])
            asked = [part[1].args[1] for part in added[first + 2].args[0][1] if part[0] == "op"]
            self.assertEqual(asked, [("n", -kind) for kind in (201, 205, 208, 211, 213)])
            for watch in watches:  # (its script's first command: the test for no fight on)
                self.assertEqual(watch.args[1:], [("n", 162), ("var", 137, 37), ("n", 10)])
                look = next(o for o in added if o.at == watch.args[0][1])
                self.assertEqual(look.code, scriptfixes.TEST)
                self.assertIn(("var", 137, 32), look.args[0][1])

    def test_rhone_comes(self):
        """Rhone comes once the Draxans' attack on the Verini guards is over (GPL 232 at C0Eh). A Draxan of it killed with
        no fight on sets a watch on the leader that calls that; the box where the Verini came out calls it for a stuck save."""
        from dsloader import gpl as gplmod, scriptfixes
        scripts, types = gplmod.load_scripts(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        over = [("n", 0xC0E), ("n", 232)]
        for number, at, code, args in ((218, 0x1, scriptfixes.SIGHT, over + [("var", 137, 37), ("n", 10)]),
                                       (232, 0xC, 0x14, over)):
            old = scripts["GPL ", number]
            fixed = scriptfixes.repaired(number, old, [r for r in ravscripts.SCRIPT_DETOURS if r.script == number],
                                         ravscripts.SEQUEL_LONGEST)
            ops = sorted(gplmod.decode(fixed, types), key=lambda o: o.at)
            start = next(o for o in ops if o.at == at)
            self.assertEqual(start.code, scriptfixes.JUMP)
            test, branch, call, *rest = [o for o in ops if o.at >= start.args[0][1]]
            self.assertEqual((test.code, branch.code), (scriptfixes.TEST, scriptfixes.IF))
            for flag in (480, 513):
                self.assertIn(("var", 141, flag), test.args[0][1])
            self.assertEqual(("var", 137, 32) in test.args[0][1], number == 218)  # (the box has its own test for a fight)
            self.assertEqual((call.code, call.args), (code, args))
            self.assertEqual(rest[0].code == scriptfixes.EXIT, number == 232)
            self.assertIn(branch.args[0][1], [o.at for o in rest])

    def test_last_shots(self):
        """The Cosmos (GPL 123) notes the Lord Warrior's or the Tarrasque's death and only then sets the watch that asks for
        both, as the watch can end the script; the keep's death script (GPL 5) sets its own after its switch."""
        from dsloader import gpl as gplmod, scriptfixes
        scripts, types = gplmod.load_scripts(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        leader = [("var", 137, 37), ("n", 10)]
        for number, over in ((123, 0xE4), (5, 0x1F8)):
            old = scripts["GPL ", number]
            fixed = scriptfixes.repaired(number, old, [r for r in ravscripts.SCRIPT_DETOURS if r.script == number],
                                         ravscripts.SEQUEL_LONGEST)
            ops = sorted(gplmod.decode(fixed, types), key=lambda o: o.at)
            places = {o.at for o in ops}
            added = [o for o in ops if o.at >= len(old)]
            watch = [("n", over), ("n", number)] + leader
            watches = [i for i, o in enumerate(added) if (o.code, o.args) == (scriptfixes.SIGHT, watch)]
            before = [(added[i - 1].code, added[i - 1].args) for i in watches]
            if number == 123:
                self.assertEqual(before, [(0x16, [("n", 1), ("var", 13, flag)]) for flag in (317, 318)])
            else:
                self.assertEqual([code for code, _ in before], [scriptfixes.IF])
                case = next(o for o in added if o.code == 0x27)
                self.assertEqual(next(o for o in added if o.at == case.args[1][1]).code, 0x61)  # (its way out: the switch's end)
            for o in added:
                if o.code == scriptfixes.IF:
                    self.assertIn(o.args[0][1], places)

    def test_runner_is_dead(self):
        """Halla (GPL 240) and Leaftop (242) take Runner for dead when they have come (flag 534), haven't got away (526) and
        stand nowhere, before they ask for the flag Runner's own death script sets (536); then their own first test."""
        from dsloader import gpl as gplmod, scriptfixes
        scripts, types = gplmod.load_scripts(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        for number, at, asks in ((240, 0x5E, 526), (242, 0x4, 536)):
            old = scripts["GPL ", number]
            fixed = scriptfixes.repaired(number, old, [r for r in ravscripts.SCRIPT_DETOURS if r.script == number],
                                         ravscripts.SEQUEL_LONGEST)
            ops = {o.at: o for o in gplmod.decode(fixed, types)}
            self.assertEqual(ops[at].code, 0x64)
            test, branch, flag, count, end, own, back = (o for _, o in sorted(ops.items()) if o.at >= ops[at].args[0][1])
            for part in (534, 526, 536):
                self.assertIn(("var", 141, part), test.args[0][1])
            self.assertIn(("n", 999), test.args[0][1])
            self.assertEqual((branch.code, branch.args), (scriptfixes.IF, [("n", end.at)]))
            self.assertEqual((flag.args, count.args), ([("n", 1), ("var", 13, 536)], [("n", 50), ("var", 7, 26)]))
            self.assertEqual((own.code, own.args), (scriptfixes.TEST, [("expr", [("var", 141, asks), "==", ("n", 1)])]))
            self.assertEqual((back.code, back.args), (0x64, [("n", at + 7)]))

    def test_helmine_net(self):
        """Helmine's talk (GPL 3) gives one of her Nets +1 after the Stalker Cloak: taken from her, made and handed
        over by GPL 27 at 491 as the cloak is, then back to her script."""
        own = gff.read_gff(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        from dsloader import gpl as gplmod, scriptfixes
        _, types = gplmod.load_scripts(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        code = own[("GPL ", 3)]
        fixed = scriptfixes.repaired(3, code, [r for r in ravscripts.SCRIPT_DETOURS if r.script == 3],
                                     ravscripts.SEQUEL_LONGEST)
        ops = [(o.code, o.args) for o in gplmod.decode(fixed, types) if o.at > len(code)]
        net = ("n", -ravscripts.HELMINE_NET)
        self.assertIn((0x5C, [("n", 137), net, ("n", -1), ("n", 9999)]), ops)  # (its spell: as many as it counts for)
        self.assertIn((0x14, [("n", 491), ("n", 27)]), ops)
        self.assertTrue(any(c == 0x16 and repr(net) in repr(a) for c, a in ops))  # (the net made)
        self.assertEqual(fixed[0x4EA], 0x64)  # (the jump to it, where the cloak's hand-over was)

    def test_abelard_takes_the_fruit(self):
        """Abelard (GPL 304) takes a fruit whole, by his menu or one used on him: as many as the word at its +02h says,
        its spell, which a TAKE counts as a pile's number (#1998)."""
        from dsloader import gpl as gplmod, scriptfixes
        scripts, types = gplmod.load_scripts(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        old = scripts["GPL ", 304]
        mends = [r for r in ravscripts.SCRIPT_DETOURS if r.script == 304]
        fixed = scriptfixes.repaired(304, old, mends, ravscripts.SEQUEL_LONGEST)
        ops = [o for o in gplmod.decode(fixed, types) if o.at >= len(old)]
        self.assertEqual(repr(ops).count("code=92, args=[('var', 130, 3)"), 2)
        self.assertNotIn("code=92, args=[('n', 1)", repr(ops))
        for spell in ravscripts.ABELARD_FRUIT.values():
            self.assertEqual(sum(o.code == 0x16 and o.args == [("n", spell), ("var", 2, 3)] for o in ops), 2)
        self.assertNotIn("130, 3)", repr(gplmod.decode(old, types)))  # (a local number the script leaves alone)
        self.assertNotIn("('var', 2, 3)", repr(gplmod.decode(old, types)))
        objects = gff.read_gff(open(os.path.join(WOTR, "OBJEX.GFF"), "rb").read())
        asked = {-o.args[1][1] for o in gplmod.decode(scripts["MAS ", 52], types)
                 if o.code == 0x70 and o.args[0] == ("n", -520)}
        self.assertEqual(asked, set(ravscripts.ABELARD_FRUIT))
        for fruit, spell in ravscripts.ABELARD_FRUIT.items():
            record = ravitems._first_record(objects, fruit)
            self.assertEqual((struct.unpack_from("<H", record, 2)[0], struct.unpack_from("<H", record, 0x10)[0]), (spell, spell))

    def test_quelles(self):
        """Quelles (GPL 109): the weapon she promises is made and handed over (GPL 27 at 491), and what the two have
        said of each other (number 74) is kept when she has been asked too often."""
        own = gff.read_gff(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        from dsloader import gpl as gplmod, scriptfixes
        _, types = gplmod.load_scripts(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        code = bytearray(own[("GPL ", 109)])
        _, at, was, now = ravscripts.SCRIPT_FIXES["quelles_remembers"]
        self.assertEqual(bytes(code[at:at + len(was)]), was)
        code[at:at + len(now)] = now
        fixed = scriptfixes.repaired(109, bytes(code), [r for r in ravscripts.SCRIPT_DETOURS if r.script == 109],
                                     ravscripts.SEQUEL_LONGEST)
        ops = {o.at: o for o in gplmod.decode(fixed, types)}
        kept = ("expr", ["(", ("var", 135, 74), "|", ("n", 16), ")"])
        self.assertEqual((ops[at].code, ops[at].args), (0x16, [kept, ("var", 7, 74)]))
        self.assertEqual(ops[at + len(now)].code, scriptfixes.ENDIF)
        self.assertEqual(ops[0x134].code, 0x64)
        added = [(o.code, o.args) for o in ops.values() if o.at > len(code)]
        self.assertTrue(any(c == 0x16 and repr(("n", -652)) in repr(a) for c, a in added))
        self.assertIn((0x14, [("n", 491), ("n", 27)]), added)

    def test_tome_reads(self):
        """Matthias's tome (GPL 184) counts its reads in a number of its own, no longer in 28, which a new area's
        start (GPL 27) sets to 0, and is full again a week after the last; no script of the game uses its numbers."""
        from dsloader import gpl as gplmod, scriptfixes
        scripts, types = gplmod.load_scripts(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        old = scripts["GPL ", 184]
        chunk, at, was, now = ravscripts.SCRIPT_FIXES["tome_266"]
        self.assertEqual((chunk, old[at:at + len(was)], len(now)), (184, was, len(was)))
        code = old[:at] + now + old[at + len(now):]
        repairs = [r for r in ravscripts.SCRIPT_DETOURS if r.script == 184]
        self.assertEqual([r.what for r in repairs], ["tome_filled", "tome_read"])
        fixed = scriptfixes.repaired(184, code, repairs, ravscripts.SEQUEL_LONGEST)
        ops = gplmod.decode(fixed, types)
        reads, hour = ("var", 135, ravscripts.TOME_READS), ("var", 135, ravscripts.TOME_HOUR)
        self.assertNotIn(repr(("var", 135, 28)), repr([o.args for o in ops]))
        added = [(o.code, o.args) for o in ops if o.at > len(old)]
        since = ["(", "(", ravscripts.CLOCK, "/", ("n", 3600), ")", "-", hour, ")", ">=", ("n", 168)]
        self.assertEqual(added[0], (scriptfixes.TEST, [("expr", ["(", reads, ">", ("n", 6), ")", "and", "(", *since, ")"])]))
        self.assertEqual([c for c, _ in added], [0x18, 0x3E, 0x16, 0x67, 0x18, 0x3E, 0x64, 0x06, 0x16, 0x64])
        full = next(o for o in ops if o.at > len(old) and o.code == 0x3E)
        self.assertEqual(fixed[full.args[0][1]], scriptfixes.ENDIF)  # (not yet a week: past the setting to 0)
        for key, code in scripts.items():
            text = repr([o.args for o in gplmod.decode(code, types)])
            for number in (ravscripts.TOME_READS, ravscripts.TOME_HOUR):
                self.assertFalse(f"('var', 135, {number})" in text or f"('var', 7, {number})" in text, key)

    def test_portal_view(self):
        """The Templar building's cabinet portal (GPL 300) sets the region's sector and whole-map view limits
        before it moves the party to the meeting room, then goes back to unfreeze the view."""
        own = gff.read_gff(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        from dsloader import gpl as gplmod, scriptfixes
        _, types = gplmod.load_scripts(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        code = own[("GPL ", 300)]
        fixed = scriptfixes.repaired(300, code, [r for r in ravscripts.SCRIPT_DETOURS
                                                 if r.script == 300 and not r.what.startswith("reward_sound")],
                                     ravscripts.SEQUEL_LONGEST)
        ops = [(o.code, o.args) for o in gplmod.decode(fixed, types) if o.at > len(code)]
        region = ("var", 137, 40)
        self.assertEqual([c for c, _ in ops if c != 0x31], [0x22, 0x22, 0x5E, 0x64])
        self.assertIn((0x22, [("n", 34), region, ("n", 0), ("n", 0)]), ops)
        self.assertIn((0x22, [("n", 33), region, ("n", 0), ("n", 128098)]), ops)
        self.assertEqual(ops[-1], (0x64, [("n", 0x41C)]))  # (back to the view's unfreeze)
        self.assertEqual(fixed[0x411], 0x64)

    def test_tapestry_warnings(self):
        """The temple's tapestry in the eruption (GPL 218) and the archives' one after it (GPL 163) ask first. A no ends
        the script; a yes, or no eruption, runs the command the detour took the place of and goes back after it."""
        own = gff.read_gff(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        from dsloader import gpl as gplmod, scriptfixes
        _, types = gplmod.load_scripts(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        test, jump, jump_if = scriptfixes.TEST, scriptfixes.JUMP, scriptfixes.IF
        for name, flags, question in (
                ("tapestry_leaves_eruption", (ravscripts.ERUPTING, ravscripts.TAPESTRY_ON), ravscripts.LEAVE_TEMPLE),
                ("tapestry_into_lava", (ravscripts.VOLCANO_LOST,), ravscripts.ENTER_LAVA)):
            with self.subTest(name):
                repair, = (r for r in ravscripts.SCRIPT_DETOURS if r.what == name)
                code = own[("GPL ", repair.script)]
                fixed = scriptfixes.repaired(repair.script, code, [repair], ravscripts.SEQUEL_LONGEST)
                self.assertEqual(fixed[repair.at], jump)
                ops = [o for o in gplmod.decode(fixed, types) if o.at > len(code)]
                self.assertEqual(ops[0].code, test)
                self.assertTrue(all(repr(flag) in repr(ops[0].args) for flag in flags))
                self.assertIn(("str", question), [a for o in ops for a in o.args])
                after = {o.at: o for o in ops}
                asked = [o.args[0][1] for o in ops if o.code == jump_if and o.args[0][1] in after]
                self.assertEqual(len(asked), 2)  # (no eruption: past the question; a yes: past the exit)
                self.assertEqual([after[at].code for at in asked], [scriptfixes.ENDIF] * 2)
                leaves, = (o.at for o in ops if o.code == scriptfixes.EXIT)
                self.assertLess(leaves, asked[1])
                own_ops = [(o.code, repr(o.args)) for o in gplmod.decode(code, types)
                           if repair.at <= o.at < repair.at + len(repair.was)]
                self.assertEqual([(o.code, repr(o.args)) for o in ops if o.at > asked[0]][:-1], own_ops)
                self.assertEqual(ops[-1].args, [("n", repair.at + len(repair.was))])

    def test_charm_drops(self):
        """Kalaobuta's leaving handler (GPL 133) takes her Pebble to Boulder book and Toothed Club +2 whole from her, if
        she lives, and leaves each where she stood, before the game's own test of the note's flag (350) and its IF."""
        own = gff.read_gff(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        from dsloader import gpl as gplmod, scriptfixes
        _, types = gplmod.load_scripts(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        code = own[("GPL ", 133)]
        self.assertEqual(code[0x2C0:0x2C6], bytes.fromhex("279101220355"))  # (the case: -290, Kalaobuta)
        fixed = scriptfixes.repaired(133, code, [r for r in ravscripts.SCRIPT_DETOURS if r.script == 133],
                                     ravscripts.SEQUEL_LONGEST)
        ops = [(o.code, o.args) for o in gplmod.decode(fixed, types) if o.at > len(code)]
        her, square = ("var", 137, 38), [("var", 137, 33), ("var", 137, 34)]
        for item in ravscripts.KALAOBUTA_DROPS:
            take = f"code=92, args={[('n', 32767), ('n', item), her, ('n', 9999)]!r}"
            self.assertTrue(any(c == 0x18 and take in repr(args) for c, args in ops))
            self.assertIn((0x25, [("n", item), ("n", 1), *square, ("n", 6), ("n", 0)]), ops)
        self.assertEqual(ops[-3:-1], [(0x18, [("expr", [("var", 141, 350), "==", ("n", 0)])]), (0x3E, [("n", 0x354)])])
        first = next(o.at for o in gplmod.decode(fixed, types) if o.at > len(code))
        alive, (past, [(_, end)]) = ops[0], ops[1]
        self.assertEqual((alive, past), ((0x18, [("expr", [("field", 0x8026, [22]), "<", ("n", 3)])]), 0x3E))
        self.assertEqual([o.code for o in gplmod.decode(fixed, types) if o.at >= end][:2], [0x67, 0x18])  # (dead: to the note)
        self.assertLess(first, end)
        self.assertEqual(ops[-1], (0x64, [("n", 0x2F4)]))
        self.assertEqual(fixed[0x2EA], 0x64)

    def test_walkthrough_program_fixes(self):
        """The damage routine's halving branches as Shattered Lands' does (jnz: a spell all of the kinds
        guarded against), and the pop-up's discipline of a power takes power 0 as the program's other copy
        of the routine does (jl)."""
        sl = open(os.path.join(os.environ["DSUN_SL"], "DSUN.EXE"), "rb").read() if os.environ.get("DSUN_SL") else None
        exe = open(os.path.join(WOTR, "DSUN.EXE"), "rb").read()
        if sl:
            self.assertEqual(sl[0x7B56F:0x7B589], exe[0x85178:0x85187] + bytes.fromhex("7509") + exe[0x85189:0x85192])
        self.assertEqual(exe[0x62038:0x6204B], exe[0x93DA6:0x93DB3] + bytes.fromhex("7c03") + exe[0x93DB5:0x93DB9])

    def test_manual_check_decodes(self):
        """The copy's GPL 331 still decodes whole, starts with the right answer's settings and goes back to
        the script that called it (19h; after 15h, a return within a script, the caller doesn't go on)."""
        from dsloader import gpl
        data, _ = ravscripts.script_fixed(open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb").read())
        scripts, types = gpl.load_scripts(data)
        ops = gpl.decode(scripts[("GPL ", 331)], types)
        self.assertEqual([(o.code, o.args) for o in ops[1:5]],
                         [(0x16, [("n", 0), ("var", 14, 0)]), (0x16, [("n", 255), ("var", 7, 32)]),
                          (0x16, [("n", 7), ("var", 7, 29)]), (0x19, [])])

    def test_spells_manual_always_in(self):
        """The spells as the manual has them have no switch (game.ALWAYS_ON): with an older settings
        file's False every record fix is made and every program patch of theirs is in the copy. Which
        fixes are the manual's is still told by name: without those, the game's own bugs' remain."""
        skip = ravager.skipped({"spells_manual": False})
        data = open(os.path.join(WOTR, ravager.RESOURCE_FILE), "rb").read()
        (fixed, done), (every, all_done) = ravager.spell_fixed(data, skip), ravager.spell_fixed(data)
        self.assertEqual(done, all_done)
        self.assertTrue(fixed == every)
        manual = frozenset(gamepatch.SPELLS_MANUAL) | frozenset(ravager.RAV_SPELLS_MANUAL)
        mine = [p for p in ravager.PATCHES if p.name in manual]
        self.assertTrue(set(ravager.RAV_SPELLS_MANUAL) <= {p.name for p in mine})
        exe = gamepatch.patched(open(os.path.join(WOTR, "DSUN.EXE"), "rb").read(), skip, ravager.PATCHES,
                                ravager.WOTR_SIZE)
        for p in mine:
            self.assertEqual(exe[p.offset:p.offset + len(p.replacement)], p.replacement, p.name)
        _, done = ravager.spell_fixed(data, manual)
        self.assertEqual(set(done), {"cause_serious", "cause_critical", "brave_fear_21", "brave_fear_43",
                                     "brave_fear_78", "brave_fear_132", "scare_save", ravager.DODGE_FIX,
                                     *ravager.RAV_SPELL_FIXES})

    def test_produce_fire_d6(self):
        """Produce Fire's die (+1Eh) a d6 as Shattered Lands' record's, from the sequel's d4."""
        data = open(os.path.join(WOTR, ravager.RESOURCE_FILE), "rb").read()
        places = gff.index_places(data, "DATA")
        self.assertEqual(data[places[180][1] + 0x1E], 4)
        fixed, done = ravager.spell_fixed(data)
        self.assertIn("produce_fire_d6", done)
        self.assertEqual(fixed[places[180][1] + 0x1E], 6)
        self.assertIn("produce_fire_round", done)
        self.assertEqual(fixed[places[180][1] + 4:places[180][1] + 9], b"\x10\0\0\x3c\0")  # (one round, at any level)

    def test_manual_record_fixes(self):
        """The sequel's records set against its own manual (reports/ravager-spells-against-the-manual.md): each
        fix lands on the GOG release's bytes, and the decoded record says what the manual does."""
        data = open(os.path.join(WOTR, ravager.RESOURCE_FILE), "rb").read()
        places = gff.index_places(data, "DATA")
        fixed, done = ravager.spell_fixed(data)
        self.assertTrue(set(ravager.RAV_SPELL_FIXES) <= set(done))
        rec = lambda s: fixed[places[s][1]:places[s][1] + 32]
        self.assertEqual(rec(64)[4], 0x1A)  # Lower Resistance: 10 + 1 a level rounds
        self.assertEqual((rec(160)[0x1D], rec(160)[0x1E], rec(160)[4]), (0x09, 0x0A, 0x61))  # Sand Spray 1d10, 1d6 rounds
        self.assertTrue(struct.unpack_from("<H", rec(160), 0x11)[0] & 0x8000)  # (a save stops it)
        self.assertEqual((struct.unpack_from("<h", rec(216), 7)[0], rec(216)[0x1F] & 1), (60, 1))  # priest Confusion
        self.assertEqual((rec(205)[0x19], rec(205)[0x1F]), (0, 0xA1))  # Sandstorm
        self.assertEqual(rec(151)[0x1F] & 1, 0)  # Heat Exhaustion: no save
        self.assertEqual(struct.unpack_from("<Hh", rec(188), 5), (1, 600))  # Thorns of Binding: turns
        self.assertEqual((rec(227)[4], rec(230)[4]), (0x31, 0xA2))  # Sunray 1d3, Symbol of Persuasion 2d10
        self.assertEqual((rec(200)[4], struct.unpack_from("<H", rec(200), 5)[0]), (0x10, 1))  # Ironskin a level
        self.assertEqual(struct.unpack_from("<Hh", rec(158), 5), (0, -9999))  # Bestow Curse until removed, as Shattered Lands'

    def test_dodge(self):
        """Fire, cold and electricity: the spells the saving throw doubled the d20 for (flags 86h) carry
        the dodge bit (SL's CATEGORY_DODGE), Fireball and Cone of Cold among them, Hold Person not; the
        doubling gone (no_double)."""
        data = open(os.path.join(WOTR, ravager.RESOURCE_FILE), "rb").read()
        fixed, done = ravager.spell_fixed(data)
        places = gff.index_places(fixed, "DATA")
        marked = {s for s in range(ravager.SPELL_COUNT) if s in places
                  and fixed[places[s][1] + ravager.SPELL_CATEGORY] & game.CATEGORY_DODGE}
        self.assertEqual(len(marked), 31)  # (Prismatic Sphere none: pure magic now, sphere_kinds)
        self.assertTrue({27, 58, 32, 1} <= marked)  # Fireball, Cone of Cold, Lightning Bolt, Burning Hands
        self.assertNotIn(30, marked)  # Hold Person
        self.assertEqual(ravager.spell_fixed(data, {ravager.DODGE_FIX})[0][places[27][1] + 0x11], 0)
        # (the game's doubling, where Energy Containment's own is now: psionicbook, test_psionic_book.py)
        self.assertEqual(open(os.path.join(WOTR, "DSUN.EXE"), "rb").read()[0x66E59:0x66E65],
                         bytes.fromhex("f746f48600" "7408" "8a46fe" "d0e0"))


@unittest.skipUnless(WOTR, "needs Wake of the Ravager")
class WakeSlips(unittest.TestCase):
    def test_original_and_repaired_commands(self):
        from pathlib import Path
        from dsloader import gpl
        data = (Path(WOTR) / "GPLDATA.GFF").read_bytes()
        before, fields = gpl.load_scripts(data)
        fixed, done = ravscripts.script_fixed(data, skip={ravportraits.SKIP})
        after, _ = gpl.load_scripts(fixed)
        for name, (n, at, old, new) in ravscripts.SLIPS.items():
            with self.subTest(name):
                key = ("GPL ", n)
                self.assertIn(name, done)
                self.assertEqual(before[key][at:at + len(old)//2].hex(), old)
                self.assertEqual(after[key][at:at + len(new)//2].hex(), new)
        key = ("GPL ", 245)
        self.assertEqual(before[key][0x758:0x75D], bytes.fromhex("4f00628602"))
        ops = {op.at: op for op in gpl.decode(after[key], fields)}
        self.assertEqual(ops[0x758].code, 0x64)
        start = ops[0x758].args[0][1]
        loop = [op for op in ops.values() if op.at >= start][:11]
        self.assertEqual(loop[0].args, [("n", 125000), ("var", 5, 0)])
        self.assertEqual(loop[2].args, [("n", loop[7].at)])
        self.assertEqual(loop[4].args, [("n", gpl.PARTY), ("n", 30000)])
        self.assertEqual((loop[5].code, loop[5].args), (0x7F, [("var", 133, 0), ("n", 30000)]))
        self.assertEqual(loop[6].args, [("n", loop[1].at)])
        self.assertEqual(loop[7].args, [("n", gpl.PARTY), ("var", 133, 0)])
        self.assertEqual(loop[9].args, [("n", 1), ("var", 7, ravscripts.TEMPLE_PAID)])
        self.assertEqual(loop[10].args, [("n", 0x75D)])

    def test_temple_guards_raise_one_alarm(self):
        """Issue 1978: "Intruders!" only while no fight is on, and all else a guard's sight order does as it was."""
        from pathlib import Path
        from dsloader import gpl
        data = (Path(WOTR) / "GPLDATA.GFF").read_bytes()
        before, fields = gpl.load_scripts(data)
        fixed, done = ravscripts.script_fixed(data, skip={ravportraits.SKIP})
        self.assertIn("one_alarm", done)
        after, _ = gpl.load_scripts(fixed)
        key = ("GPL ", 245)
        self.assertEqual(before[key][0x4BB:0x4C8], after[key][0x4BB:0x4C8])  # (the guard turns on the party first)
        self.assertEqual(before[key][0x4E4:0x4ED], after[key][0x4E4:0x4ED])  # (then the alarm's own work, and the fight)
        old = {op.at: op for op in gpl.decode(before[key], fields)}
        ops = {op.at: op for op in gpl.decode(after[key], fields)}
        self.assertEqual(ops[0x4C8].code, 0x64)
        start = ops[0x4C8].args[0][1]
        new = [ops[at] for at in sorted(ops) if at >= start][:8]
        self.assertEqual(new[0].args, [("expr", [("var", 137, 32), "==", ("n", 0)])])
        self.assertEqual((new[1].code, new[1].args), (0x3E, [("n", new[6].at)]))
        said = [old[at] for at in (0x4C8, 0x4CB, 0x4DA, 0x4DF)]
        self.assertEqual([(op.code, op.args) for op in new[2:6]], [(op.code, op.args) for op in said])
        self.assertEqual((new[6].code, new[7].args), (0x67, [("n", 0x4E4)]))

    def test_awards_too_big_for_a_signed_word(self):
        """The Elder Brain's 100,000 and the giants' village's 200,000, run through the scripts' own commands."""
        from pathlib import Path
        from dsloader import gpl
        data = (Path(WOTR) / "GPLDATA.GFF").read_bytes()
        fixed, _ = ravscripts.script_fixed(data, skip={ravportraits.SKIP})

        def paid(source, script, at, end):
            scripts, fields = gpl.load_scripts(source)
            ops = {op.at: op for op in gpl.decode(scripts["GPL ", script], fields)}
            places, total, left = sorted(ops), 0, 0
            while at != end:
                op, after = ops[at], places[places.index(at) + 1] if at != places[-1] else end
                value = [left if a[:2] == ("var", 133) else a[1] for a in op.args if a[0] in ("n", "var")]
                if op.code == 0x16:
                    left = value[0]
                elif op.code == 0x21:
                    total += (value[1] + 0x8000 & 0xFFFF) - 0x8000  # (the game pays a signed word)
                elif op.code == 0x7F:
                    left -= value[1]
                elif op.code == 0x18:
                    test = left > 30000
                elif op.code == 0x63 and not test or op.code == 0x64:
                    after = value[0]
                at = after
            return total

        self.assertEqual([paid(source, 91, 0x13DD, 0x1400) for source in (data, fixed)], [-42144, 100000])
        self.assertEqual([paid(source, 118, 0x1D19, 0x1D21) for source in (data, fixed)], [3392, 200000])

    def test_switch_roll_survives_when_all_three_creatures_are_far(self):
        from pathlib import Path
        from dsloader import gpl, scriptchecks
        fixed, _ = ravscripts.script_fixed((Path(WOTR) / "GPLDATA.GFF").read_bytes(), skip={ravportraits.SKIP})
        scripts, fields = gpl.load_scripts(fixed)
        ops = gpl.decode(scripts["GPL ", 1], fields)
        by_at = {op.at: i for i, op in enumerate(ops)}
        # Follow the switch's three distance tests through to the selection.
        # A nearby creature takes one fallback, otherwise keep the full roll.
        for nearby in (None, -423, -523, -428):
            i = by_at[0x948]
            rolls = []
            while i < by_at[0x9B4]:
                op = ops[i]
                i += 1
                if op.code == 0x18:
                    distance, = [child for child in gpl.walk(op) if child.code == 0x80]
                    far = distance.args[1] != ("n", nearby)
                elif op.code in (0x3E, 0x3F):
                    target = by_at[op.args[0][1]]
                    self.assertGreaterEqual(target, i)
                    self.assertIn(ops[target].code, (0x3F, 0x67))
                    if op.code == 0x3F or not far:
                        i = target + 1
                elif op.code == 0x16:
                    self.assertEqual(op.args[1], ("var", 2, 3))
                    rand, = [child for child in gpl.walk(op) if child.code == 0x52]
                    rolls.append([scriptchecks.evaluate(op.args[0][1], r, 0)
                                  for r in range(rand.args[0][1] + 1)])
                else:
                    self.assertIn(op.code, (0x61, 0x67))
            self.assertEqual(rolls, [list(range(4, 10) if nearby else range(8))])

    def test_hires(self):
        from pathlib import Path
        from dsloader import gpl
        data = (Path(WOTR) / "GPLDATA.GFF").read_bytes()
        fixed, _ = ravscripts.script_fixed(data, skip={ravportraits.SKIP})
        scripts, fields = gpl.load_scripts(fixed)
        talk = scripts["GPL ", 253]
        self.assertEqual(talk[0x36:0x4E], bytes.fromhex("18e2b180270100db9100e9e1d5e2b180270100dc9100e7e1"))
        start = gpl.op_at(talk, 0xC8, fields).args[0][1]
        ops = gpl.decode(talk[start:], fields)
        def calls(code):
            return [op.args for op in ops if op.code == code]
        selected = ("var", 137, 40)
        self.assertEqual(calls(0x54), [[("n", p)] for p in (99, 97, 86)] * 2)
        self.assertEqual(calls(0x13), [[("n", 0xF0)]] * 6)
        self.assertEqual([args[0] for args in calls(0x5E)], [selected] * 6)
        self.assertEqual([args[0] for args in calls(0x25)], [("n", -n) for n in (231, 232, 233)] * 2)
        self.assertEqual(calls(0x3C), [[("n", 95), ("n", 95), selected]] * 6)
        self.assertEqual(calls(0x1C), [[("n", 0xB51), ("n", 245), selected, ("n", 10)]] * 6)
        self.assertFalse(calls(0x21))

    def test_retreat_timer(self):
        from pathlib import Path
        from dsloader import gpl
        data = (Path(WOTR) / "GPLDATA.GFF").read_bytes()
        fixed, _ = ravscripts.script_fixed(data, skip={ravportraits.SKIP})
        scripts, fields = gpl.load_scripts(fixed)
        code = scripts["GPL ", 245]
        start = gpl.op_at(code, 0xB51, fields).args[0][1]
        actor = ("field", 32806, [0])
        self.assertEqual(gpl.op_at(code, start, fields).args, [("expr", [
            "(", actor, ">=", ("n", -233), ")", "and", "(", actor, "<=", ("n", -231), ")"])])
        branch = gpl.decode(code[start:], fields)
        end = branch[1].args[0][1]
        self.assertEqual(code[end-1:end+1], bytes.fromhex("3167"))
        self.assertEqual(code[end+1:end+15], bytes.fromhex("1d89265e892600ff8f148f148f01"))
        self.assertEqual(sum(o.code == 0x5E and o.at < end-start for o in branch), 6)

    def test_story_scenes(self):
        from pathlib import Path
        from dsloader import gpl, scriptfixes
        data = (Path(WOTR) / "GPLDATA.GFF").read_bytes()
        original, _ = gpl.load_scripts(data)
        fixed, _ = ravscripts.script_fixed(data, skip={ravportraits.SKIP})
        scripts, fields = gpl.load_scripts(fixed)
        for r in ravscripts.MASTER_DETOURS + ravscripts.SCRIPT_DETOURS:
            if r.script not in (54, 55, 57, 65, 118, 235, 246, 253) and not r.what.startswith("deserters_") \
                    or r.what == "village_xp":  # (a loop: test_awards_too_big_for_a_signed_word)
                continue
            with self.subTest(r.what):
                key = ("MAS " if r in ravscripts.MASTER_DETOURS else "GPL ", r.script)
                old, new = original[key], scripts[key]
                self.assertEqual(old[r.at:r.at+len(r.was)], r.was)
                if len(r.now) == len(r.was):
                    self.assertEqual(new[r.at:r.at+len(r.now)], r.now)
                    other = old[:r.at] + b"\xff" + old[r.at+1:]
                    self.assertEqual(scriptfixes.repaired(r.script, other, [r]), other)
                    continue
                ops = {o.at: o for o in gpl.decode(new, fields)}
                self.assertEqual(ops[r.at].code, scriptfixes.JUMP)
                start = ops[r.at].args[0][1]
                expected = bytearray(r.now)
                for place in r.relocate:
                    target = start + int.from_bytes(expected[place:place+2], "big")
                    self.assertIn(ops[target].code, (scriptfixes.ELSE, scriptfixes.ENDIF))
                    expected[place:place+2] = target.to_bytes(2, "big")
                self.assertEqual(new[start:start+len(expected)], expected)
                self.assertEqual(ops[start+len(expected)].args, [("n", r.at+len(r.was))])
                other = old[:r.at] + b"\xff" + old[r.at+1:]
                self.assertEqual(scriptfixes.repaired(r.script, other, [r]), other)
        for region, script, speakers in ((54, 235, [-455]), (65, 118, [-214, -216]),
                                         (55, 253, [-458, -459, -460, -231, -232, -233])):
            with self.subTest(region=region):
                bindings = [o.args for o in gpl.decode(scripts["MAS ", region], fields)
                            if o.code == 0x6E and o.args[1] == ("n", script)]
                self.assertEqual(bindings, [[("n", 1), ("n", script), ("n", speaker)]
                                            for speaker in speakers])
        talk = gpl.decode(scripts["GPL ", 235], fields)
        self.assertEqual(talk[1].args, [("n", 83)])
        self.assertEqual([o.args[2][1] for o in talk if o.code == 0x22 and o.args[0] == ("n", 44)],
                         list(range(116, 138)))
        self.assertFalse(any(o.code in (0x5C, 0x39, 0x25, 0x3A) for o in gpl.walk(talk)))
        # The new question must test exactly the same two inventory slots
        # and objects as the two stock demands, in sword-first order.
        checks = [o.args for o in gpl.walk(talk) if o.code == 0x33]
        self.assertEqual(checks, [[("n", 32766), 16, 18, [(0, 4, ("n", -item))]]
                                  for item in (681, 801, 681, 801)])
        ops = {o.at: o for o in talk}
        other = ops[0x188].args[0][1]
        end = ops[0x19A].args[0][1]
        self.assertEqual([o.args[1] for o in talk if other < o.at < end and o.code == 0x16],
                         [("var", 14, n) for n in (4, 3, 6, 5)])

    def test_wake_object_references(self):
        from pathlib import Path
        from dsloader import dataitems, elvenevenings as ee, gff, gpl, scriptchecks, tyrfeyrs
        folder = Path(WOTR)
        data = (folder / "GPLDATA.GFF").read_bytes()
        objects = gff.read_gff((folder / "OBJEX.GFF").read_bytes())
        before = scriptchecks.missing_objects(*gpl.load_scripts(data), objects)
        self.assertEqual(set(before), {
            281, 412, 421, 440, 455, 552, 800, 911, 1004, 1016, 1340, 1341, 1342, 1602, 1925,
            1935, 1936, 2205, 3532, 3547, 3548, 3549, 4411, 5001, 5042, 5043, 5063, 5072, 5073,
            5097, 5149, 5151, 5881, 5883, 5887, 5889, 5890})
        fixed, _ = ravscripts.script_fixed(data, skip={ravportraits.SKIP})
        made = ravscripts.scenery(objects)
        built = {**objects, **made}
        sheets = [r for (kind, _), chunk in objects.items() if kind == "RDFF"
                  for r in dataitems.records(chunk)[0] if r.kind == ravager.SHEET_KIND]
        for hire, runner in ((458, 231), (459, 232), (460, 233)):
            with self.subTest(runner=runner):
                self.assertEqual(made["OJFF", runner], objects["OJFF", hire])
                rows, _ = dataitems.records(made["RDFF", runner])
                self.assertEqual([r.kind for r in rows], [2, 3])
                self.assertEqual(rows[0].data[ravager.creature_field(game.CREATURE_SIDE)], 1)
                self.assertNotIn(rows[1].number, {s.number for s in sheets})
                self.assertNotIn(rows[1].data[14:16], {s.data[14:16] for s in sheets})
                self.assertEqual(struct.unpack_from("<H", rows[0].data, game.CREATURE_SHEET_INDEX)[0], rows[1].number)
                self.assertEqual(rows[1].data[game.SHEET_XP_VALUE:game.SHEET_XP_VALUE + 4], bytes(4))
        self.assertEqual(made["OJFF", 216], objects["OJFF", 9])
        self.assertNotIn(("RDFF", 216), made)
        self.assertEqual(made["OJFF", 455], objects["OJFF", 567])
        for n in (216, 455):
            rows, _ = dataitems.records(built["RDFF", n])
            self.assertEqual([r.kind for r in rows], [2, 3])
            self.assertEqual(int.from_bytes(rows[0].data[6:8], "little", signed=True), -n)
        self.assertFalse(ravscripts.scenery(built))
        # The small ore car is not the big one's right half: "Stay here" (EA7h) sends the car it brought away, no other.
        self.assertEqual(made["OJFF", 5043], objects["OJFF", 5044])
        self.assertEqual({(at, dict(ops).get("n")) for at, ops in (
            (o.at, [a for a in o.args if a[0] == "n"][:1]) for o in gpl.decode(gpl.load_scripts(fixed)[0]["GPL ", 79], gpl.load_scripts(fixed)[1])
            if o.at in (0xD50, 0xD63, 0xD76, 0xEA7))}, {(at, -5043) for at in (0xD50, 0xD63, 0xD76, 0xEA7)})
        for obj in (5001, 5043, 5890):
            item = dataitems.records(built["RDFF", obj])[0][0].data
            self.assertEqual(int.from_bytes(item[:2], "little", signed=True), -obj)
        after = scriptchecks.missing_objects(*gpl.load_scripts(fixed), built)
        self.assertEqual(set(before) - set(after), {412, 421, 455, 552, 800, 911, 1016, 2205, 4411, 5001, 5043, 5063, 5890})
        self.assertEqual(set(after) - set(before),
                         {tyrfeyrs.OBJECT, ee.FIRE, *ee.DANCERS, ee.GAMBLER, ee.TRADER})  # (made with the figures: objects_fixed)
        self.assertNotIn(("GPL", 74, 0x101E), after[281])
        self.assertNotIn(("GPL", 74, 0x11EA), after[440])
        scripts, fields = gpl.load_scripts(fixed)
        for at in (0x404, 0x431):
            select = gpl.op_at(scripts["GPL ", 123], at, fields)
            self.assertEqual(select.args[1], ("var", 2, 4))
            number, = [child for child in gpl.walk(select) if child.code == 0x1E]
            self.assertEqual(number.args, [("n", -551)])


if __name__ == "__main__":
    unittest.main()
