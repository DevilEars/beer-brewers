# Mains safety notes for review

This page restates the electrical-safety points already written in the lean, comfortable and from-scratch plan specs. It is a design note to discuss with a licensed electrician and an electronics engineer. It is not a wiring certificate, a Certificate of Compliance (CoC), or a product approval. Nothing in these plans has been built, measured, safety-tested or certified.

The comfortable plan switches a **2400 W** DigiBoil element (~**10.4 A** at 230 V). The from-scratch plan targets a **2200 W** weldless element (~**9.6 A** at 230 V) plus a **25 W** pump. Both are meant to run from **one dedicated SANS 164-1 16 A** socket at **230 V / 50 Hz**. The specs say not to fit a 3 kW or 3.6 kW element on this plug (13–15.7 A continuous), and not to share the socket with other heavy loads through a multi-plug adaptor.

## SSR and heatsinking

Both the comfortable and from-scratch plans use a **40 A SSR** (from-scratch names the KSI240D40-L). An SSR switching about **10 A** is stated to give off roughly **12 W** of heat and needs a proper heatsink with somewhere for the heat to go. The comfortable kit heatsink is about **81 mm** tall in a **90 mm**-deep IP65 box — described as tight. An optional 12 V 60 mm fan is listed, but it needs a 12 V PSU (unpriced) and a vent or cut-out that will reduce the IP65 rating unless designed. The from-scratch layout puts the SSR inside the box and the heatsink outside over a gasketed cut-out of about **46 × 60 mm** (measure the SSR); that cut-out changes the IP rating and is flagged for review. The from-scratch test plan asks for a 30-minute boil with the heatsink below about **70 °C**, to be checked against the KSI datasheet.

The KSI240D40-L control input is specified as **4–32 V DC**. An ESP32 GPIO is only **3.3 V**, so the from-scratch board drives the SSR from **+5 V** through a BC337 low-side switch (J3.1 = +5 V, J3.2 = collector). The comfortable plan uses the SSR control input in the same 3–32 V DC class, from the D1 Mini via the chosen GPIO. The SSR control pair is low-voltage and should be sleeved where it passes through the 230 V zone. Mains path: L from the MCB to SSR terminal 1, SSR terminal 2 to the element L, element N back to the MCB N.

## Earth leakage and RCD

**SANS 10142-1** covers premises wiring — the distribution board, socket circuits and earth leakage — and does not certify a home-made appliance. Socket outlets must be protected by earth leakage with a tripping current of **30 mA**. A summary of **SANS 10142-1:2026 (Edition 3.3)** says new socket circuits need **non-auto-reclosing** earth leakage of **≤ 30 mA** (cited as clause 6.7.5); the current SABS text should be checked.

Every plan adds two layers:

1. The distribution-board earth-leakage unit on the brew socket, tested with its test button before brew day.
2. An extra **in-line 16 A / 30 mA RCD** (RS PRO, 2-pole, 30 ms trip, rewireable, IP66, for 7.5–10 mm cable, no cord included). A licensed electrician terminates it with a SANS 164-1 plug and lead. It does not replace the DB device. No South African 3-pin plug-in 30 mA adaptor with a confirmed price was found. Schuko (Type F) PRCDs do not fit a SANS 164-1 socket.

If an RCD trips more than once: stop, unplug, and have the system checked. Never reset and carry on, and do not bypass it.

## Earthing

Protective earth (green/yellow) must run unbroken from the plug's earth pin to the **kettle body**, the **element earth**, the **pump**, and any **metal enclosure parts**. Never cut or bypass the earth pin. On the from-scratch board, **PE never touches the PCB**; it lands on the PE bar. An electrician should check earth continuity and insulation resistance before first use and after any change. The from-scratch test plan asks for continuity from the plug PE pin to the kettle, element sheath, pump and heatsink, plus insulation resistance of L+N to PE.

## Fusing and cable ratings

The from-scratch protection stack is: DB earth leakage, the in-line RCD, an **in-box 16 A 2-pole MCB**, and **T1A** (5×20, time-lag) fuses on the PCB — **F1** on the Mornsun LH05-10B05 (5 V 1 A) mains input, **F2** on the pump live. A **430 V MOV** (ZOV10D431K) sits across L–N after F1. The electrician sizes the MCB, PE bar and flex. For the element circuit, the specs say to expect at least **1.5 mm²**, with conductor size, ferrules and terminals left to the electrician. The chosen in-line RCD is specified for **7.5–10 mm** cable.

## Enclosure, creepage and use

The chosen control box is an **IP65** polycarbonate enclosure, **240 × 160 × 90 mm** (Communica ENL241610P). Keep the box and plugs above and away from the kettle, the tap and steam, on a dry surface. The from-scratch PCB targets a routed slot at least **2 mm** wide between mains and low-voltage copper, with **≥ 8 mm creepage and clearance** (reinforced insulation at 230 V), to be checked against a relevant standard (for example IEC 60335-1 or IEC 62368-1). Never dry-fire an element. Pumps must be primed and must not run dry.

## SANS 10142-1 and electrician sign-off

A general-purpose South African socket is **SANS 164-1, 16 A, 250 V~**. Prefer LOA / reputable certification on plugs and leads. If any fixed wiring changes, a registered electrician must issue a **CoC**. Electrician sign-off is required before any mains wiring you have built is powered, any element is mounted or rewired, a new socket or circuit is added, or (on the comfortable plan) the DigiBoil element is intercepted for the SSR. Intercepting that element is premises/appliance mains work, not a first-time DIY live job.

Sources already cited in the plan specs: [SAFEhouse sockets guide](https://safehousesa.co.za/guide-sockets/), [Elite Energy on SANS 10142-1](https://www.eliteenergy.co.za/blog/articles/stove-circuit-earth-leakage-sans-10142-1.html), [RS PRO in-line RCD](https://za.rs-online.com/web/p/rcd-plugs/2818923/).
