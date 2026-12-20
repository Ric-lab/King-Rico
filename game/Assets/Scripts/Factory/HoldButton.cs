using UnityEngine;
using UnityEngine.EventSystems;

namespace KingRico.Factory {
    // A big button that reacts on the touch itself (not on release) and knows while it is held,
    // so a finger resting on SOLTAR keeps the cannon firing. It sinks a little while pressed.
    public class HoldButton : MonoBehaviour,IPointerDownHandler,IPointerUpHandler,IPointerExitHandler {
        public System.Action onPress;
        public bool held;
        public float heldFor;
        Vector3 rest=Vector3.one;
        void Awake(){rest=transform.localScale;}
        public void OnPointerDown(PointerEventData e){held=true;heldFor=0;onPress?.Invoke();}
        public void OnPointerUp(PointerEventData e){held=false;}
        public void OnPointerExit(PointerEventData e){held=false;}
        void Update(){
            if(held)heldFor+=Time.unscaledDeltaTime;
            var target=held?rest*.93f:rest;
            transform.localScale=Vector3.Lerp(transform.localScale,target,1-Mathf.Exp(-Time.unscaledDeltaTime*25));
        }
    }
}
