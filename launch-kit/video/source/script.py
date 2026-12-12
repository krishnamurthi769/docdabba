"""
The film and the short, scene by scene. Every claim is true of the product as built: no invented numbers.

kind: what the scene shows. shot: which product screen (captured from the real app with made-up patients).
"""
FILM = [  # 16:9, about 70 seconds
    dict(id="hook", kind="title", line="After a hospital discharge, the doctor says: eat light, soft food, with no oil.",
         title="“Eat light. Soft food. No oil.”", sub="What every family hears at discharge"),
    dict(id="problem", kind="title", line="But at home, families are tired. So patients eat whatever is easy.",
         title="At home, everyone is tired.", sub="So patients eat whatever is easy", dark=True),
    dict(id="brand", kind="logo", line="DocDabba fixes that. Recovery meals, cooked the way your doctor advised.",
         title="Recovery meals, cooked the way your doctor advised."),
    dict(id="scan", kind="screen", shot="scan_form", device="laptop", line="Send a photo of the prescription.",
         caption="1  Send the prescription", focus="scan_box"),
    dict(id="read", kind="screen", shot="scan_result", device="laptop",
         line="It is read twice, and fixed safety rules, not A.I., choose the food.",
         caption="2  Read twice. Rules choose the food", focus="result_plan"),
    dict(id="safety", kind="screen", shot="scan_result", device="laptop",
         line="A diabetic patient on an antibiotic? Sugary foods and paneer are swapped, with a timing note for the box.",
         caption="Medicines and illnesses change the menu", focus="result_notes", zoom=1.6),
    dict(id="dietitian", kind="screen", shot="admin_review", device="laptop",
         line="A registered dietitian checks every plan before anything is cooked.",
         caption="3  A dietitian approves every plan", focus="next_step"),
    dict(id="planner", kind="screen", shot="track_change", device="phone",
         line="Families plan each day: swap a dish, or skip a day. Only choices that are safe for them.",
         caption="4  Families adjust each day, safely", focus="radios"),
    dict(id="extras", kind="screen", shot="track_extras", device="phone",
         line="They can even add a meal for the person caring for them.",
         caption="Add a caregiver meal", focus="extras"),
    dict(id="kitchen", kind="screen", shot="kitchen", device="laptop",
         line="The kitchen gets one prep sheet, the rider gets the route, and families get WhatsApp updates.",
         caption="5  Kitchen, delivery and updates", focus="totals"),
    dict(id="proof", kind="stats", line="Menus for twenty conditions. Pay only after approval. Privacy built in.",
         stats=[("20", "condition menus"), ("2", "warm boxes a day"), ("0", "cooking before approval")]),
    dict(id="end", kind="end", line="DocDabba. Not a restaurant. A recovery diet.",
         title="Not a restaurant. A recovery diet.", sub="Now taking our first families"),
]

SHORT = [  # 9:16, about 30 seconds
    dict(id="hook", kind="title", line="Back home after typhoid? The doctor said: eat light.", title="Back home after typhoid?", sub="The doctor said: eat light."),
    dict(id="scan", kind="screen", shot="m_scan", device="phone_full", line="Send us the prescription.", caption="Send the prescription"),
    dict(id="plan", kind="screen", shot="track_day", device="phone_full", line="A dietitian approves your seven-day plan.", caption="A dietitian approves your plan", focus="strip"),
    dict(id="change", kind="screen", shot="track_change", device="phone_full", line="Swap a dish or skip a day. Only safe choices.", caption="Swap a dish. Skip a day.", focus="radios"),
    dict(id="end", kind="end", line="Two warm dabbas a day. DocDabba.", title="Two warm dabbas a day.", sub="Recovery meals, the way your doctor advised"),
]
