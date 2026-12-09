import raw from "./academicTaxonomy.json";
export const taxonomy=raw;
export type AcademicFilter={faculty:string;department:string;category:string;collection:string};
export const emptyAcademicFilter:AcademicFilter={faculty:"",department:"",category:"",collection:""};
const tagMap:Record<string,string[]>=taxonomy.book_tags;
const departmentMap:Record<string,string[]>=taxonomy.book_departments;
export const departments=taxonomy.faculties.flatMap(f=>f.departments.map(d=>({...d,faculty:f.id})));
export type Collection={id:string;title:string;description:string;books?:string[];categories?:string[]};
function belongs(book:string,d:typeof departments[number],plan?:LivePlan){return plan?.department?plan.department===d.id:departmentMap[book]?departmentMap[book].includes(d.id):d.categories.some(t=>tagsFor(book,plan).includes(t))}
export const collections:Collection[]=[...taxonomy.collections,...departments.map(d=>({id:"department:"+d.id,title:d.title+" · Bölüm koleksiyonu",description:"UYM editoryal bölüm eşleştirmesine göre önerilen kitaplar.",books:Object.keys(tagMap).filter(b=>belongs(b,d))}))];
export type LivePlan={book_id:string;title:string;department:string|null;category:string|null};
export function tagsFor(book:string,plan?:LivePlan){return plan?.category?[...new Set([plan.category,...(tagMap[book]??[])])]:tagMap[book]??[]}
export function matchesAcademic(book:string,f:AcademicFilter,plan?:LivePlan){
 const tags=tagsFor(book,plan);
 if(f.category&&!tags.includes(f.category))return false;
 if(f.department){const d=departments.find(d=>d.id===f.department);if(!d||!belongs(book,d,plan))return false}
 if(f.faculty){const group=taxonomy.faculties.find(x=>x.id===f.faculty);if(!group||!departments.some(d=>d.faculty===group.id&&belongs(book,d,plan)))return false}
 if(f.collection){if(f.collection.startsWith("department:")){const d=departments.find(x=>x.id===f.collection.slice(11));if(!d||!belongs(book,d,plan))return false}else{const c=collections.find(c=>c.id===f.collection);if(!c||!(c.books?.includes(book)||c.categories?.some(t=>tags.includes(t))))return false}}
 return true;
}
export function categoryTitles(book:string,plan?:LivePlan){return tagsFor(book,plan).map(id=>taxonomy.categories.find(c=>c.id===id)?.title??id)}
export function validateTaxonomy(){
 const unique=(ids:string[])=>new Set(ids).size===ids.length;
 const cats=new Set(taxonomy.categories.map(c=>c.id));
 if(!unique(taxonomy.faculties.map(f=>f.id))||!unique(departments.map(d=>d.id))||!unique([...cats])||cats.size!==taxonomy.categories.length||!unique(collections.map(c=>c.id)))throw Error("Duplicate taxonomy ID");
 for(const d of departments)if(!d.categories.length||d.categories.some(c=>!cats.has(c)))throw Error("Invalid department categories: "+d.id);
 for(const [book,tags] of Object.entries(tagMap))if(!/^UYM-(?!000)[0-9]{3}$/.test(book)||!tags.length||!unique(tags)||tags.some(t=>!cats.has(t)))throw Error("Invalid book tags: "+book);
 for(const [book,ids] of Object.entries(departmentMap))if(!Object.hasOwn(tagMap,book)||!ids.length||!unique(ids)||ids.some(id=>!departments.some(d=>d.id===id)))throw Error("Invalid book department: "+book);
 for(const c of collections)if((!c.books?.length&&!c.categories?.length)||c.books?.some(b=>!Object.hasOwn(tagMap,b))||c.categories?.some(t=>!cats.has(t)))throw Error("Invalid collection: "+c.id);
}
