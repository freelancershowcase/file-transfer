# Room Service | Godot audio mapping

Use the asset index to resolve each cue below to a file. IDs omit extensions. Variant ranges such as `_01…03` refer to three independent takes. Keep the existing position anchors, volume controls and sound captions in `scripts/kitchen_audio.gd`. The current build's shared event IDs can dispatch more specific cues using the food, vessel, medium or story state already available at the interaction.

## Existing one-shot events

| Existing event | Select from these cues |
| --- | --- |
| `burner` | `gas_ignite` on successful ignition. Use `burner_knob_down` on reduction and `turn_pan_off` on shutoff. |
| `chop` | `knife_dice_onion_01…03`, `knife_dice_carrot_01…03`, `mince_garlic`, `mince_herbs`, `raw_chicken_trim`, or the ingredient's own slicing cue. |
| `drop_cold` | `drop_into_cold_pan` for cold pan contact. Use `board_set_down` when swapping boards and `raw_fish_set_on_board` on fish prep. |
| `drop_hot` | `hake_into_hot_oil_01…03` for oil, `dry_hake_hits_hot_pan` for a dry pan, `chicken_hits_pan` for poultry, `vegetables_into_hot_pan` for vegetables, and `bacon_starts_to_render` for bacon. |
| `drop_wet` | `drop_into_water` for general stock or water, `lower_fillet_into_poach` for gentle poaching, and `lower_food_into_oil_bath` for immersion in oil. |
| `ferry` | `ferry_reverse_horn` from the hotel, `tangier_ferry_departure_horn` at the port in Night Seven. |
| `lid` | `pot_lid_seat` or `pot_lid_lift` at the pot, `set_plate_cover` or `remove_plate_cover` at the pass. |
| `lift_arrive` | `lift_arrival_bell` on successful arrival. Play `lift_hatch_open` only when the hatch opens. |
| `lift_motor` | `lift_motor_up` or `lift_motor_down` once at movement start. |
| `locker` | `locker_latch_open` or `locker_latch_close`. Door, cupboard and hatch calls use their own foley. |
| `message` | `message_sent_one_tick` for the ordinary outgoing signal and `message_delivered_two_ticks` on the authored Night Five delivery at 04:00. |
| `oil` | `film_pan_with_oil` for a thin film or `measure_oil_bath` for a larger quantity. |
| `oven` | `oven_door_open`, `oven_rack_slide`, `oven_door_close`. Dispatch at each physical step if exposed separately. |
| `paper` | `unfold_receipt` on the folded receipt or plan, `tear_receipt_ticket` on tearing, `touch_face_down_photo` at the locker, `wrap_teaspoon_in_paper` for the wrapped return. |
| `pat` | `pat_fish_dry` or `pat_potato_dry` at the prep surface. |
| `phone` | `telephone_ring_desk` for the local incoming ring and `telephone_ringback_309` for the extension in-world. |
| `pinch` | `pinch_salt` or `pinch_cumin` on the actual ingredient release. |
| `plate` | `plate_food_soft_01…03`, `warm_plate_place_01…03`, `set_serving_tray_01…03`, or `anonymous_plate_set_down_above` where the story calls for it. |
| `pour` | `pour_cold_water`, `pour_vegetable_stock`, `pour_milk_from_carton`, `pour_beaten_egg_into_pan`, `pour_caramel_into_mould`, or `fill_custard_mould`. |
| `receiver` | `telephone_pickup` / `telephone_hangup` at the handset. At the stove use `burner_knob_down` on reduction and `probe_insert` then `probe_readout` on probing. |
| `sink` | `wash_hands`, `wash_produce`, `wash_board`, or `rub_pan_at_sink`. Add `sink_running` only for actual flow, then `sink_tap_shutoff` on the stop. |
| `skin_pull` | `skin_catches_and_tears` when a fillet is turned before release. |
| `step` | `step_kitchen_tile_01…03`, `step_west_stair_01…03`, or `step_private_stair_01…03` under Hope's feet. Reserve `ducted_slipper_scuff` for its scene. |
| `stir` | `stir_thick_lentils_01…03`, `stir_broth`, `stir_pepper_soup`, `stir_rice`, or `stir_egg_gently`. Choose `taste_with_spoon` for tasting. |
| `turn` | `turn_released_fillet_01…03`, `turn_chicken_with_tongs`, or `fold_omelette` once the food actually moves. |
| `whisk` | `beat_eggs_for_fold` or `mix_custard_gently` based on the dish. |

## Existing loop and ending slots

| Original slot | New cue or cue family |
| --- | --- |
| `room/kitchen` | `kitchen_fluorescent_hum` during service, `kitchen_near_close` at empty closing time. Put `refrigerator_compressor` on its own source if spatial separation is available. |
| `room/fry` | `fry_wet_initial`, `fry_settled_crackle`, and `fry_crisp_low_moisture` for the pan. Reserve `deep_fry_bubbles` for food in an oil bath. |
| `room/simmer` | `poach_near_silent`, `simmer_light_uncovered`, `simmer_thick_stew`, `simmer_lid_on`, `stock_pot_low`, or `boil_rolling`, according to liquid, heat, vessel and lid. |
| `room/gas` | `gas_flame_low` while fuel is lit. |
| `score/service` | `n01_work_loop` for Night One or the corresponding work loop for each later night. |
| `score/after_hours` | `n01_after_hours_loop` for Night One or the corresponding after-hours loop for each later night. |
| `score/served`, `score/unserved` | `n01_served_ending` or `n01_unserved_ending` once on Night One's existing ending condition. Use later one-shots from the story cue sheet when those scenes are implemented. |

## Cookware states and story routing

- Cue the hand or utensil move first. Follow with contact, then fade in a heat bed only if the new cookware state supports it. A cold pan gets contact alone. New moisture in a hot pan can briefly increase crackle before the settled bed takes over. On lid placement crossfade to the muted simmer. Do not restart a sustained stream on every update.
- Keep poaching, boiling, steaming, and the oven bath distinct. For flan, play sugar, caramel, custard, strain, mould fill and bath as discrete actions. The oven bath plays muted. Cooling is fridge and bag foley. Finish with rim release, mould tap and inversion.
- Let the same story clue come from the same source throughout the game. Put the tray stand knocks by the stand, ringback at the shaft, and the archive and modern idents through their correct receivers. Apply route conditions before calling any music, foley or captions for a branch event.
- Give the score a 1.5–3 second crossfade between separate beds. Duck music by roughly 6 dB under a critical phone call, clue or recorded line and restore it smoothly. Preserve any player volume and caption preferences.
- Start with `Kitchen`, `Ambience` and `Music` buses and the gain values in the index. Use positional players for mono actions. Play stereo room beds and score through flat players. Enable looping only for the Ogg streams marked `loop: true`. When using optional stems, start the two stems together and leave the corresponding full mix muted. The finished pack includes both independently usable full mixes and stem pairs.

[Godot Ogg Vorbis reference](https://docs.godotengine.org/en/stable/classes/class_audiostreamoggvorbis.html) · [Story cue sheet](Story_Cue_Sheet.md)
