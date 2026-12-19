using UnityEngine;
using UnityEngine.EventSystems;

// Touch area of a key (an invisible raycast image of the Slot prefab): pressing it reaches
// RicoGame.KeyDown, lifting the finger anywhere releases the key.
public sealed class RicoKey : MonoBehaviour,IPointerDownHandler,IPointerUpHandler {
    public const int Menu=0,Spin=1,Minus=2,Plus=3,Reward=4;
    [SerializeField] RicoGame game;
    [SerializeField] int key;
    public void OnPointerDown(PointerEventData e)=>game.KeyDown(key,Time.time);
    public void OnPointerUp(PointerEventData e)=>game.KeyUp(Time.time);
}
