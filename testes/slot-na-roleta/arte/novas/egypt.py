from mathutils import Matrix

LONGE = 327, 1000, 262, 133, 104                                         # a segunda pirâmide: eixo, distância, pé, altura e meia largura
VIRA = 24                                                               # graus que a Esfinge vira para o lado do King


def gira(cx, cy, graus):
    """Vira tudo que está na cena em volta de um eixo em pé."""
    m = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(radians(graus), 4, 'Z') @ Matrix.Translation((-cx, -cy, 0))
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.matrix_world = m @ o.matrix_world
