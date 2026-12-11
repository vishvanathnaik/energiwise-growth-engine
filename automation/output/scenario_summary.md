# Lead-management demo — scenario summary (SYNTHETIC)

Simulation window: 2027-01-11 → 2027-03-12 · contacts: 4 scenarios + 120 synthetic batch + 0 local website submissions

## S1_new_educational
- Final: journey **high_intent_consultation**, status **sales_ready**, score **88** (grade A), segment new_pv_family
- Messages sent: DOI, E1, E2, E3, E4, T1, T2, T3
- Journey steps: E1=sent, E2=sent, E3=sent, E4=sent, E5=cancelled, T2_reminder_if_booked=sent, sales_followup_check=done, T3_offer_followup=sent
- Score breakdown: fit.ownership=yes +20; fit.property_type=detached +10; fit.in_service_area=True +10; fit.consumption_band=4000_6000 +7; intent.timeline=researching +2; intent.interest=pv_battery +10; behaviour.booked_consultation +15; behaviour.calculator_complete +5; behaviour.email_click x3 +9

## S2_high_intent
- Final: journey **high_intent_consultation**, status **consultation_booked**, score **99** (grade A), segment independence
- Messages sent: T1, T2, T3
- Journey steps: T2_reminder_if_booked=sent, sales_followup_check=done, T3_offer_followup=sent
- Score breakdown: fit.ownership=yes +20; fit.property_type=detached +10; fit.in_service_area=True +10; fit.consumption_band=gt6000 +10; intent.timeline=0_3 +20; intent.interest=ems +6; intent.phone_provided +5; behaviour.booked_consultation +15; behaviour.pricing_page_view +3

## S3_inactive
- Final: journey **inactive_reengagement**, status **dormant**, score **48** (grade C), segment retrofit
- Messages sent: DOI, E1, E2, E3, E4, E5, R1, R2
- Journey steps: E1=sent, E2=sent, E3=sent, E4=sent, E5=sent, R1=sent, R2=sent, R_pause=paused
- Score breakdown: fit.ownership=yes +20; fit.property_type=semi_terraced +8; fit.in_service_area=True +10; fit.consumption_band=2500_4000 +4; intent.timeline=6_12 +6; intent.interest=battery_retrofit +10; behaviour.inactive_30d -10

## S4_unsubscribe
- Final: journey **new_educational**, status **unsubscribed**, score **26** (grade D), segment new_pv_family
- Messages sent: DOI, E1, E2
- Journey steps: E1=sent, E2=sent, E3=cancelled_unsubscribed, E4=cancelled_unsubscribed, E5=cancelled_unsubscribed
- Score breakdown: fit.ownership=planned +8; fit.property_type=semi_terraced +8; fit.in_service_area=True +10; fit.consumption_band=2500_4000 +4; intent.timeline=researching +2; intent.interest=unsure +4; behaviour.inactive_30d -10

## Batch
Grade mix: A=19, B=72, C=29, D=4
Open tasks in priority queue: 109 · HubSpot import rows: 124 · offline conversions: 25 · email previews: 5
