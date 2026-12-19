using UnityEngine;
using UnityEngine.EventSystems;

// A touch area of the menu: acts on the click (pointer up), or on the press for fullscreen, which
// the browser grants only inside the touch that follows the request.
public sealed class RicoTap : MonoBehaviour,IPointerClickHandler,IPointerDownHandler {
    [SerializeField] RicoMenu menu;
    [SerializeField] int action;
    public void OnPointerDown(PointerEventData e){if(action==RicoMenu.Full)menu.Tap(action);}
    public void OnPointerClick(PointerEventData e){if(action!=RicoMenu.Full)menu.Tap(action);}
}
