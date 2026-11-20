"""Geometry settings for the five pilot garments."""
# Thickness (m), bevel width (m), material slots to thicken, and the slot whose lips are beveled.
PILOTS = {
    'Top_hoodie': (.0035, .0012, ('Top', 'TopAccent'), 'TopAccent'),
    'Outer_varsity': (.003, .001, ('Outer', 'OuterAccent', 'OuterRib'), 'OuterRib'),
    'Bottom_pleated': (.0025, .0008, ('Bottom',), 'Bottom'),
    'Shoes_sneakers': (.004, .0012, ('Shoes', 'ShoesAccent'), 'ShoesAccent'),
    'Bottom_cargo': (.0035, .001, ('Bottom', 'BottomAccent'), 'BottomAccent'),
}
FINISH_REVISION = 1

