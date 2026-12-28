# Your own test photos

The assignment asks for photos you took yourself. Put them here.

1. Take the photos below with a phone, held at chest height like a wearable camera. Do not tidy the
   framing too much: a blind user would not.
2. Save them here using the file names below, or your own.
3. In `expected.csv`, write what you would want to hear **before** running HueSpeak.
4. Run `python scripts/evaluate.py` using the project's Python (see the main README).
5. Open `test_results.csv` and write an observation for each photo, especially the misses.

| File | Photo | What it tests |
|---|---|---|
| 01_plain_shirt.jpg | A plain shirt on a bed, filling the frame | The most common real question |
| 02_white_shirt_dim.jpg | A white shirt in a dim room | White measured as grey |
| 03_navy_or_black.jpg | Navy or black trousers | A pair of colours people mix up |
| 04_striped_or_checked.jpg | A patterned shirt | Pattern and second colour |
| 05_outfit_mirror.jpg | A full outfit in a mirror or on a friend | Several garments in one answer |
| 06_socks_mismatched.jpg | Two different socks side by side | Finding a matching pair |
| 07_banana_or_mango.jpg | Fruit that is partly ripe | Two colours on one item |
| 08_mug_on_table.jpg | A coloured mug on a table | Item against background |
| 09_item_in_hand.jpg | A bottle or pen held in the hand | Skin must not be the answer |
| 10_warm_bulb.jpg | A white or blue item under a yellow bulb | Tinted light |
| 11_wall.jpg | A painted wall | No object at all |
| 12_outdoors.jpg | A garden or street | A wide view |
| 13_very_dark.jpg | Anything with the lights off | Asking for more light |
| 14_blurry.jpg | A moving item | Poor photo |
| 15_vehicle.jpg | A parked car, bike or auto | Finding a vehicle by colour |

Avoid recognisable faces and number plates: the submission link is public.
