import {Buffer} from 'node:buffer';
export async function unpack(blob,secret){
 const bytes=Buffer.from(blob,'base64');
 const key=await crypto.subtle.importKey('raw',Buffer.from(secret,'base64'),'AES-GCM',false,['decrypt']);
 const raw=await crypto.subtle.decrypt({name:'AES-GCM',iv:bytes.subarray(0,12)},key,bytes.subarray(12));
 const {profile,pdf}=JSON.parse(new TextDecoder().decode(raw));
 const buffer=Buffer.from(pdf,'base64');
 if(buffer.subarray(0,5).toString()!=='%PDF-'||!profile.email)throw Error('Invalid applicant');
 return {profile,file:{name:'Sharvil_AIML.pdf',mimeType:'application/pdf',buffer}};
}
