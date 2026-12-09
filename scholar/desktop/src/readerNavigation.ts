export type WheelState={last:number;direction:number;armed:boolean;sum:number;turned:boolean};
export const emptyWheelState=():WheelState=>({last:-Infinity,direction:0,armed:false,sum:0,turned:false});
/** A gesture starting inside a page cannot turn it through inertial overscroll.
 * A new gesture at the edge can turn once, until the user releases/restarts it. */
export function advanceWheel(state:WheelState,now:number,delta:number,atEdge:boolean,ready:boolean):{state:WheelState;turn:boolean}{
 if(!Number.isFinite(delta)||!delta)return {state,turn:false};
 const direction=Math.sign(delta),fresh=now-state.last>=170||direction!==state.direction;
 const next:WheelState=fresh?{last:now,direction,armed:atEdge&&ready,sum:0,turned:false}:{...state,last:now};
 if(!ready){next.armed=false;next.turned=true;return {state:next,turn:false}}
 if(!atEdge){next.armed=false;next.sum=0;return {state:next,turn:false}}
 if(!next.armed||next.turned)return {state:next,turn:false};
 next.sum+=Math.min(Math.abs(delta),120);
 if(next.sum<38)return {state:next,turn:false};
 next.turned=true;next.sum=0;return {state:next,turn:true};
}
export type ReaderMode="pdf"|"live";
export type PageIntent={page:number;source:"direct"|"wheel";landing:"top"|"bottom"};
