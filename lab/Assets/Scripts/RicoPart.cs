using UnityEngine;

// A piece of the screen painted by RicoGame each frame, in the order the game calls it.
public abstract class RicoPart : MonoBehaviour {
    protected RicoGame game;
    protected RicoPainter paint=>game.Painter;
    public void Bind(RicoGame owner){game=owner;}
}
