using UnityEngine;

// A part of the slot screen animated by RicoGame each frame, in the order the game calls it.
// Its elements are objects of the Slot prefab, referenced in the inspector.
public abstract class RicoPart : MonoBehaviour {
    protected RicoGame game;
    public virtual void Bind(RicoGame owner){game=owner;}
}
