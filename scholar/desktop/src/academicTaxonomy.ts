import raw from "./academicTaxonomy.json";
export const taxonomy=raw;
export type AcademicFilter={faculty:string;department:string;category:string;collection:string};
export const emptyAcademicFilter:AcademicFilter={faculty:"",department:"",category:"",collection:""};
const tagMap:Record<string,string[]>=taxonomy.book_tags;
export const departments=taxonomy.faculties.flatMap(f=>f.departments.map(d=>({...d,faculty:f.id})));
export type Collection={id:string;title:string;description:string;books?:string[];categories?:string[]};
export const collections:Collection[]=[...taxonomy.collections,...departments.map(d=>({id:"department:"+d.id,title:d.title+" · Bölüm koleksiyonu",description:"UYM editoryal konu eşleştirmesine göre önerilen kitaplar.",categories:d.categories}))];
export function tagsFor(book:string){return tagMap[book]??[]}
export function matchesAcademic(book:string,f:AcademicFilter){
 const tags=tagsFor(book);
 if(f.category&&!tags.includes(f.category))return false;
 if(f.department){const d=departments.find(d=>d.id===f.department);if(!d||!d.categories.some(t=>tags.includes(t)))return false}
 if(f.faculty){const group=taxonomy.faculties.find(x=>x.id===f.faculty);if(!group||!group.departments.some(d=>d.categories.some(t=>tags.includes(t))))return false}
 if(f.collection){const c=collections.find(c=>c.id===f.collection);if(!c||!(c.books?.includes(book)||c.categories?.some(t=>tags.includes(t))))return false}
 return true;
}
export function categoryTitles(book:string){return tagsFor(book).map(id=>taxonomy.categories.find(c=>c.id===id)?.title??id)}
export function validateTaxonomy(){
 const unique=(ids:string[])=>new Set(ids).size===ids.length;
 const cats=new Set(taxonomy.categories.map(c=>c.id));
 if(!unique(taxonomy.faculties.map(f=>f.id))||!unique(departments.map(d=>d.id))||!unique([...cats])||cats.size!==taxonomy.categories.length||!unique(collections.map(c=>c.id)))throw Error("Duplicate taxonomy ID");
 for(const d of departments)if(!d.categories.length||d.categories.some(c=>!cats.has(c)))throw Error("Invalid department categories: "+d.id);
 for(const [book,tags] of Object.entries(tagMap))if(!/^UYM-(?!000)[0-9]{3}$/.test(book)||!tags.length||!unique(tags)||tags.some(t=>!cats.has(t)))throw Error("Invalid book tags: "+book);
 for(const c of collections)if((!c.books?.length&&!c.categories?.length)||c.books?.some(b=>!Object.hasOwn(tagMap,b))||c.categories?.some(t=>!cats.has(t)))throw Error("Invalid collection: "+c.id);
}
