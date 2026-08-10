import { readFile } from "node:fs/promises";

const files = ["data/policy_documents.csv", "data/policy_clauses.csv", "data/policy_assertions.csv"];
const tables = Object.fromEntries(await Promise.all(files.map(async file => [file, parseCsv(await readFile(file,"utf8"))])));
const documents = new Set(tables[files[0]].rows.map(row => row.document_code));
const clauses = new Set(tables[files[1]].rows.map(row => row.clause_code));
const assertionCodes = new Set();
const errors = [];

for (const row of tables[files[1]].rows) if (!documents.has(row.document_code)) errors.push(`Unknown document ${row.document_code} in ${row.clause_code}`);
for (const row of tables[files[2]].rows) {
  if (!clauses.has(row.clause_code)) errors.push(`Unknown clause ${row.clause_code} in ${row.assertion_code}`);
  if (assertionCodes.has(row.assertion_code)) errors.push(`Duplicate assertion ${row.assertion_code}`);
  assertionCodes.add(row.assertion_code);
  if (row.review_status === "HUMAN_APPROVED" || row.review_status === "PUBLISHED") errors.push(`Candidate package must not pre-publish ${row.assertion_code}`);
  if (!row.normalized_statement || !row.predicate || !row.rule_code || !row.scope_code) errors.push(`Incomplete assertion ${row.assertion_code}`);
}
if (errors.length) { console.error(errors.join("\n")); process.exit(1); }
console.log(JSON.stringify({ status:"PASS", documents:documents.size, clauses:clauses.size, assertions:assertionCodes.size, publication_state:"REVIEW_REQUIRED" },null,2));

function parseCsv(text) {
  const records=[]; let row=[]; let cell=""; let quoted=false;
  for(let i=0;i<text.length;i++){const ch=text[i];if(ch==='"'){if(quoted&&text[i+1]==='"'){cell+='"';i++;}else quoted=!quoted;}else if(ch===','&&!quoted){row.push(cell);cell="";}else if((ch==='\n'||ch==='\r')&&!quoted){if(ch==='\r'&&text[i+1]==='\n')i++;row.push(cell);cell="";if(row.some(value=>value!==""))records.push(row);row=[];}else cell+=ch;}
  if(cell||row.length){row.push(cell);records.push(row);} const headers=records.shift();
  records.forEach((record,index)=>{if(record.length!==headers.length)throw new Error(`CSV row ${index+2} has ${record.length} columns; expected ${headers.length}.`);});
  return { headers,rows:records.map(record=>Object.fromEntries(headers.map((header,index)=>[header,record[index]]))) };
}

