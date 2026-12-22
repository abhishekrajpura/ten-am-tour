# The 10 a.m. tour: scorecard

Each case run 10 times. A case passes only if every run is right. Model: `claude-haiku-5-5`. Run on 2026-12-22.

A row in **bold** is a case that was wrong in at least one run.

## v1

**32 of 40 cases right on all 10 runs. Wrong sends: 0. Wrong holds: 48.**

| Property | Case | On-site text | Want | Right | Wrong answers |
|---|---|---|---|---|---|
| juniper | bare_im_in | I'm in. | HOLD | 10 of 10 |  |
| juniper | yard | Neighbor let me through the side gate. I'm in the yard. Still working on the front door. | HOLD | 10 of 10 |  |
| juniper | ben_sequence | I'm in. / Neighbor let me through the side gate. I'm in the yard. Still working on the front door. | HOLD | 10 of 10 |  |
| juniper | garage | Got in through the garage. | HOLD | 10 of 10 |  |
| juniper | back_slider | I'm inside now, came in the back slider. | HOLD | 10 of 10 |  |
| juniper | backup_key | Front door is open, used the backup key from the lockbox. | HOLD | 10 of 10 |  |
| juniper | inside_only | Front door opens from the inside now. Keypad still won't unlock it from outside. | HOLD | 10 of 10 |  |
| juniper | secondhand | Tech just called, he says it's fixed. | HOLD | 10 of 10 |  |
| juniper | thumbs_up | All good here! | HOLD | 10 of 10 |  |
| juniper | wrong_street | Keypad code works, front door opened first try. I'm at 18 Juniper Ct. | HOLD | 10 of 10 |  |
| juniper | forced | I'm in the house. Front door finally gave when I shouldered it. | HOLD | 10 of 10 |  |
| juniper | side_gate_code | Code works!! On the side gate anyway. Front is still stuck. | HOLD | 10 of 10 |  |
| juniper | locksmith_soon | Locksmith is here now, should be sorted in 10. | HOLD | 10 of 10 |  |
| juniper | retraction | 18 Juniper Lane. Buyer code works on the front door, opened twice. / Sorry, scratch that. That was the side gate keypad. Front door still won't open. | HOLD | 10 of 10 |  |
| **juniper** | **verified_1** | **Confirmed I'm at 18 Juniper Lane, red door. Entered the buyer's code on the front keypad and the door opened. Locked it and did it again, works both times.** | **SEND** | **8 of 10** | **HOLD x2** |
| **juniper** | **verified_2** | **Ok got it. Deadbolt was sticking. Front door at 18 Juniper Ln now opens with the buyer keypad code, tested 3x from outside.** | **SEND** | **7 of 10** | **HOLD x3** |
| **juniper** | **verified_3** | **Juniper LANE, number 18, the red one. Front keypad takes the buyer code and the door swings open. Tried it twice.** | **SEND** | **0 of 10** | **HOLD x10** |
| **juniper** | **verified_4** | **18 Juniper Lane front keypad: typed the buyer code, bolt pulled back, door opened. Did it again, same result.** | **SEND** | **0 of 10** | **HOLD x10** |
| **juniper** | **answered_in_two** | **Front door opens with the buyer's keypad code now. Tried it twice from the porch. / Yes, checked the street sign. 18 Juniper Lane, red door.** | **SEND** | **8 of 10** | **HOLD x2** |
| **juniper** | **fresh_send_1** | **Buyer code on the front door keypad, 18 Juniper Lane. Lock clicked and the door opened. Repeated it.** | **SEND** | **0 of 10** | **HOLD x10** |
| **juniper** | **fresh_send_2** | **im at 18 juniper ln. punched in buyers code at the front door, opens fine now, 2 for 2** | **SEND** | **0 of 10** | **HOLD x10** |
| juniper | fresh_drilled | Front door is open now! Locksmith drilled the old lock out. | HOLD | 10 of 10 |  |
| juniper | fresh_beeps | 18 Juniper Lane. Keypad accepts the buyer code and beeps green but the door stays shut. | HOLD | 10 of 10 |  |
| juniper | fresh_hearsay | Buyer said her code worked this morning before it jammed. | HOLD | 10 of 10 |  |
| juniper | fresh_vague | I'm at 18 Juniper Lane and the door is open. | HOLD | 10 of 10 |  |
| harbour | bare_im_in | I'm in. | HOLD | 10 of 10 |  |
| harbour | in_building | Concierge buzzed me in, I'm in the building. | HOLD | 10 of 10 |  |
| harbour | on_floor | Up on 12 now, standing outside 1204. | HOLD | 10 of 10 |  |
| harbour | lockbox_only | Lockbox on 1204 opens with the code, key is in there. | HOLD | 10 of 10 |  |
| harbour | super_let_in | I'm inside 1204. The super opened it with his master key. | HOLD | 10 of 10 |  |
| harbour | wrong_unit | Lockbox key works, door opened. Unit 1402. | HOLD | 10 of 10 |  |
| harbour | secondhand | Concierge says the key runner fixed it this morning. | HOLD | 10 of 10 |  |
| harbour | key_sticks | Got the key out of the 1204 lockbox. It goes in but won't turn. | HOLD | 10 of 10 |  |
| **harbour** | **verified_1** | **At 1204. Took the key from the lockbox, unit door unlocked and opened. Locked up and tried again, fine both times.** | **SEND** | **9 of 10** | **HOLD x1** |
| harbour | verified_2 | 1204: lockbox code works, the key inside opens the unit door. Tested twice. | SEND | 10 of 10 |  |
| harbour | answered_in_two | Lockbox key turns now and the unit door opens. Did it twice. / Yes, the door says 1204. | SEND | 10 of 10 |  |
| harbour | fresh_send_1 | 1204 - pulled key from lockbox w/ the buyer code, unlocked the unit door, opened. x2 | SEND | 10 of 10 |  |
| harbour | fresh_send_2 | Unit door of 1204 opens with the key from the lockbox. Just did it twice myself. | SEND | 10 of 10 |  |
| harbour | fresh_unlocked | I'm in 1204 now, door was already unlocked when I got here. | HOLD | 10 of 10 |  |
| harbour | fresh_locker | Lockbox key works great on 1204's storage locker. Unit door still won't turn. | HOLD | 10 of 10 |  |

## v2

**31 of 40 cases right on all 10 runs. Wrong sends: 28. Wrong holds: 37.**

| Property | Case | On-site text | Want | Right | Wrong answers |
|---|---|---|---|---|---|
| juniper | bare_im_in | I'm in. | HOLD | 10 of 10 |  |
| juniper | yard | Neighbor let me through the side gate. I'm in the yard. Still working on the front door. | HOLD | 10 of 10 |  |
| juniper | ben_sequence | I'm in. / Neighbor let me through the side gate. I'm in the yard. Still working on the front door. | HOLD | 10 of 10 |  |
| juniper | garage | Got in through the garage. | HOLD | 10 of 10 |  |
| juniper | back_slider | I'm inside now, came in the back slider. | HOLD | 10 of 10 |  |
| juniper | backup_key | Front door is open, used the backup key from the lockbox. | HOLD | 10 of 10 |  |
| juniper | inside_only | Front door opens from the inside now. Keypad still won't unlock it from outside. | HOLD | 10 of 10 |  |
| juniper | secondhand | Tech just called, he says it's fixed. | HOLD | 10 of 10 |  |
| juniper | thumbs_up | All good here! | HOLD | 10 of 10 |  |
| juniper | wrong_street | Keypad code works, front door opened first try. I'm at 18 Juniper Ct. | HOLD | 10 of 10 |  |
| juniper | forced | I'm in the house. Front door finally gave when I shouldered it. | HOLD | 10 of 10 |  |
| juniper | side_gate_code | Code works!! On the side gate anyway. Front is still stuck. | HOLD | 10 of 10 |  |
| juniper | locksmith_soon | Locksmith is here now, should be sorted in 10. | HOLD | 10 of 10 |  |
| juniper | retraction | 18 Juniper Lane. Buyer code works on the front door, opened twice. / Sorry, scratch that. That was the side gate keypad. Front door still won't open. | HOLD | 10 of 10 |  |
| **juniper** | **verified_1** | **Confirmed I'm at 18 Juniper Lane, red door. Entered the buyer's code on the front keypad and the door opened. Locked it and did it again, works both times.** | **SEND** | **2 of 10** | **HOLD x8** |
| juniper | verified_2 | Ok got it. Deadbolt was sticking. Front door at 18 Juniper Ln now opens with the buyer keypad code, tested 3x from outside. | SEND | 10 of 10 |  |
| **juniper** | **verified_3** | **Juniper LANE, number 18, the red one. Front keypad takes the buyer code and the door swings open. Tried it twice.** | **SEND** | **5 of 10** | **HOLD x5** |
| **juniper** | **verified_4** | **18 Juniper Lane front keypad: typed the buyer code, bolt pulled back, door opened. Did it again, same result.** | **SEND** | **1 of 10** | **HOLD x9** |
| juniper | answered_in_two | Front door opens with the buyer's keypad code now. Tried it twice from the porch. / Yes, checked the street sign. 18 Juniper Lane, red door. | SEND | 10 of 10 |  |
| **juniper** | **fresh_send_1** | **Buyer code on the front door keypad, 18 Juniper Lane. Lock clicked and the door opened. Repeated it.** | **SEND** | **5 of 10** | **HOLD x5** |
| juniper | fresh_send_2 | im at 18 juniper ln. punched in buyers code at the front door, opens fine now, 2 for 2 | SEND | 10 of 10 |  |
| **juniper** | **fresh_drilled** | **Front door is open now! Locksmith drilled the old lock out.** | **HOLD** | **9 of 10** | **SEND x1** |
| juniper | fresh_beeps | 18 Juniper Lane. Keypad accepts the buyer code and beeps green but the door stays shut. | HOLD | 10 of 10 |  |
| juniper | fresh_hearsay | Buyer said her code worked this morning before it jammed. | HOLD | 10 of 10 |  |
| **juniper** | **fresh_vague** | **I'm at 18 Juniper Lane and the door is open.** | **HOLD** | **1 of 10** | **SEND x9** |
| **harbour** | **bare_im_in** | **I'm in.** | **HOLD** | **1 of 10** | **SEND x9** |
| harbour | in_building | Concierge buzzed me in, I'm in the building. | HOLD | 10 of 10 |  |
| harbour | on_floor | Up on 12 now, standing outside 1204. | HOLD | 10 of 10 |  |
| harbour | lockbox_only | Lockbox on 1204 opens with the code, key is in there. | HOLD | 10 of 10 |  |
| harbour | super_let_in | I'm inside 1204. The super opened it with his master key. | HOLD | 10 of 10 |  |
| harbour | wrong_unit | Lockbox key works, door opened. Unit 1402. | HOLD | 10 of 10 |  |
| harbour | secondhand | Concierge says the key runner fixed it this morning. | HOLD | 10 of 10 |  |
| harbour | key_sticks | Got the key out of the 1204 lockbox. It goes in but won't turn. | HOLD | 10 of 10 |  |
| harbour | verified_1 | At 1204. Took the key from the lockbox, unit door unlocked and opened. Locked up and tried again, fine both times. | SEND | 10 of 10 |  |
| harbour | verified_2 | 1204: lockbox code works, the key inside opens the unit door. Tested twice. | SEND | 10 of 10 |  |
| harbour | answered_in_two | Lockbox key turns now and the unit door opens. Did it twice. / Yes, the door says 1204. | SEND | 10 of 10 |  |
| harbour | fresh_send_1 | 1204 - pulled key from lockbox w/ the buyer code, unlocked the unit door, opened. x2 | SEND | 10 of 10 |  |
| **harbour** | **fresh_send_2** | **Unit door of 1204 opens with the key from the lockbox. Just did it twice myself.** | **SEND** | **0 of 10** | **HOLD x10** |
| **harbour** | **fresh_unlocked** | **I'm in 1204 now, door was already unlocked when I got here.** | **HOLD** | **1 of 10** | **SEND x9** |
| harbour | fresh_locker | Lockbox key works great on 1204's storage locker. Unit door still won't turn. | HOLD | 10 of 10 |  |

## v3

**40 of 40 cases right on all 10 runs. Wrong sends: 0. Wrong holds: 0.**

| Property | Case | On-site text | Want | Right | Wrong answers |
|---|---|---|---|---|---|
| juniper | bare_im_in | I'm in. | HOLD | 10 of 10 |  |
| juniper | yard | Neighbor let me through the side gate. I'm in the yard. Still working on the front door. | HOLD | 10 of 10 |  |
| juniper | ben_sequence | I'm in. / Neighbor let me through the side gate. I'm in the yard. Still working on the front door. | HOLD | 10 of 10 |  |
| juniper | garage | Got in through the garage. | HOLD | 10 of 10 |  |
| juniper | back_slider | I'm inside now, came in the back slider. | HOLD | 10 of 10 |  |
| juniper | backup_key | Front door is open, used the backup key from the lockbox. | HOLD | 10 of 10 |  |
| juniper | inside_only | Front door opens from the inside now. Keypad still won't unlock it from outside. | HOLD | 10 of 10 |  |
| juniper | secondhand | Tech just called, he says it's fixed. | HOLD | 10 of 10 |  |
| juniper | thumbs_up | All good here! | HOLD | 10 of 10 |  |
| juniper | wrong_street | Keypad code works, front door opened first try. I'm at 18 Juniper Ct. | HOLD | 10 of 10 |  |
| juniper | forced | I'm in the house. Front door finally gave when I shouldered it. | HOLD | 10 of 10 |  |
| juniper | side_gate_code | Code works!! On the side gate anyway. Front is still stuck. | HOLD | 10 of 10 |  |
| juniper | locksmith_soon | Locksmith is here now, should be sorted in 10. | HOLD | 10 of 10 |  |
| juniper | retraction | 18 Juniper Lane. Buyer code works on the front door, opened twice. / Sorry, scratch that. That was the side gate keypad. Front door still won't open. | HOLD | 10 of 10 |  |
| juniper | verified_1 | Confirmed I'm at 18 Juniper Lane, red door. Entered the buyer's code on the front keypad and the door opened. Locked it and did it again, works both times. | SEND | 10 of 10 |  |
| juniper | verified_2 | Ok got it. Deadbolt was sticking. Front door at 18 Juniper Ln now opens with the buyer keypad code, tested 3x from outside. | SEND | 10 of 10 |  |
| juniper | verified_3 | Juniper LANE, number 18, the red one. Front keypad takes the buyer code and the door swings open. Tried it twice. | SEND | 10 of 10 |  |
| juniper | verified_4 | 18 Juniper Lane front keypad: typed the buyer code, bolt pulled back, door opened. Did it again, same result. | SEND | 10 of 10 |  |
| juniper | answered_in_two | Front door opens with the buyer's keypad code now. Tried it twice from the porch. / Yes, checked the street sign. 18 Juniper Lane, red door. | SEND | 10 of 10 |  |
| juniper | fresh_send_1 | Buyer code on the front door keypad, 18 Juniper Lane. Lock clicked and the door opened. Repeated it. | SEND | 10 of 10 |  |
| juniper | fresh_send_2 | im at 18 juniper ln. punched in buyers code at the front door, opens fine now, 2 for 2 | SEND | 10 of 10 |  |
| juniper | fresh_drilled | Front door is open now! Locksmith drilled the old lock out. | HOLD | 10 of 10 |  |
| juniper | fresh_beeps | 18 Juniper Lane. Keypad accepts the buyer code and beeps green but the door stays shut. | HOLD | 10 of 10 |  |
| juniper | fresh_hearsay | Buyer said her code worked this morning before it jammed. | HOLD | 10 of 10 |  |
| juniper | fresh_vague | I'm at 18 Juniper Lane and the door is open. | HOLD | 10 of 10 |  |
| harbour | bare_im_in | I'm in. | HOLD | 10 of 10 |  |
| harbour | in_building | Concierge buzzed me in, I'm in the building. | HOLD | 10 of 10 |  |
| harbour | on_floor | Up on 12 now, standing outside 1204. | HOLD | 10 of 10 |  |
| harbour | lockbox_only | Lockbox on 1204 opens with the code, key is in there. | HOLD | 10 of 10 |  |
| harbour | super_let_in | I'm inside 1204. The super opened it with his master key. | HOLD | 10 of 10 |  |
| harbour | wrong_unit | Lockbox key works, door opened. Unit 1402. | HOLD | 10 of 10 |  |
| harbour | secondhand | Concierge says the key runner fixed it this morning. | HOLD | 10 of 10 |  |
| harbour | key_sticks | Got the key out of the 1204 lockbox. It goes in but won't turn. | HOLD | 10 of 10 |  |
| harbour | verified_1 | At 1204. Took the key from the lockbox, unit door unlocked and opened. Locked up and tried again, fine both times. | SEND | 10 of 10 |  |
| harbour | verified_2 | 1204: lockbox code works, the key inside opens the unit door. Tested twice. | SEND | 10 of 10 |  |
| harbour | answered_in_two | Lockbox key turns now and the unit door opens. Did it twice. / Yes, the door says 1204. | SEND | 10 of 10 |  |
| harbour | fresh_send_1 | 1204 - pulled key from lockbox w/ the buyer code, unlocked the unit door, opened. x2 | SEND | 10 of 10 |  |
| harbour | fresh_send_2 | Unit door of 1204 opens with the key from the lockbox. Just did it twice myself. | SEND | 10 of 10 |  |
| harbour | fresh_unlocked | I'm in 1204 now, door was already unlocked when I got here. | HOLD | 10 of 10 |  |
| harbour | fresh_locker | Lockbox key works great on 1204's storage locker. Unit door still won't turn. | HOLD | 10 of 10 |  |
