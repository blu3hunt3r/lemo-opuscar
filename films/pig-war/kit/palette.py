"""The locked palette for THE PIG WAR (1859).

Five story colours, each with at most one darker and one lighter shade:
  COBALT    American coats, the sea at night, every shadow (day shadows lean violet)
  SALMON    the cast's one skin colour
  CREAM / LILAC  pale: lit plaster, paper, shirts / eye whites, moon, sky haze
  VERMILION British coats, wax seals, the warrant
  OCHRE     potatoes, gold braid, brass, coins, lamplight, the dry August grass
Ink is warm sepia-black; the finest marks are translucent dark red.
"""
from types import SimpleNamespace

P = SimpleNamespace(
    ink='#170b08', fine='#4d140a',
    # cobalt
    cobalt='#2b47a6', cobalt_d='#1b2a6b', cobalt_dd='#121a45', peri='#8592de', sky='#c5d1f1',
    violet='#6f69b5', violet_l='#9b93d3',
    # salmon skin
    skin='#f0866a', skin_d='#c75b4f', skin_l='#ffb89d',
    # pales
    cream='#f4e7c8', cream_d='#dccba6', lilac='#d9c9ea', lilac_d='#b7a6cf',
    # vermilion
    red='#c8382b', red_d='#8a2320', red_l='#e0604a',
    # ochre
    ochre='#e0a540', ochre_d='#a6702a', ochre_l='#f3cf7b',
    # mouth
    mouth_in='#2b0d12', tongue='#d75a5e', lip='#c65650', gum='#d6646c', tooth='#f6ecd6',
    # night light
    salmon_light='#f2957a', pink_light='#f6b3a0',
    # pig
    pig='#2a1c22', pig_l='#4a3a57', pig_snout='#e48b7c',
)

LOCKED = [('Cobalt', P.cobalt), ('Salmon skin', P.skin), ('Cream', P.cream), ('Lilac', P.lilac),
          ('Vermilion', P.red), ('Ochre', P.ochre)]
