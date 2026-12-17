// Normalized cycle times shared by the renderer and the audio cues.
const delays=[0,.16,.08,.32,.24];
export const laneDelay=(i,depth)=>delays[(i+depth)%5];
export const oreImpact=i=>.709+i*.022;
export const metalImpact=.47;
