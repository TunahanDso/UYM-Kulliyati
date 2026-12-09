import {useState} from "react";
import {createRoot} from "react-dom/client";
import {MarkupLayer,MarkupTools,type Mark,type Tool} from "../src/Markup";
import "../src/styles.css";
function Test(){
 const [marks,setMarks]=useState<Mark[]>([]),[tool,setTool]=useState<Tool>("read"),[color,setColor]=useState("#2463eb"),[width,setWidth]=useState(3);
 return <><MarkupTools tool={tool} setTool={setTool} color={color} setColor={setColor} width={width} setWidth={setWidth} undo={()=>{}} redo={()=>{}} clear={()=>setMarks([])} save={()=>{}} dirty={true} busy={false} ready={true} canUndo={false} canRedo={false}/><div style={{position:"relative",width:700,height:800,background:"white",margin:30}}><MarkupLayer marks={marks} tool={tool} color={color} width={width} disabled={false} change={setMarks}/></div><pre id="marks">{JSON.stringify(marks)}</pre></>
}
createRoot(document.getElementById("root")!).render(<Test/>);
