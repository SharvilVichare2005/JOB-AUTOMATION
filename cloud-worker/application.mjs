import {boards,fill} from './match.mjs';
export async function prepare(page,job,applicant){
 const url='https://job-boards.greenhouse.io/embed/job_app?for='+job.board+'&token='+job.id;
 if(!boards.includes(job.board)||!/^\d+$/.test(String(job.id))||job.url!==url||page.url()!==url)return 'unverified';
 const state=await fill(page,job,applicant.profile);
 if(state!=='review required'||page.url()!==url)return state;
 const upload=page.locator('input#resume[type=file]');
 if(await upload.count()!==1)return 'manual upload required';
 await upload.setInputFiles(applicant.file);
 await page.getByText(applicant.file.name,{exact:true}).waitFor({state:'visible',timeout:10000});
 return 'prepared';
}
export async function submitReviewed(page,job,applicant,claim){
 if(await prepare(page,job,applicant)!=='prepared'||page.url()!==job.url)return 'review required';
 if(await page.locator('input:invalid,textarea:invalid,select:invalid,[aria-invalid=true],input[type=checkbox],input[type=radio]').count())return 'review required';
 if(await page.getByText(/confirm you.re a human|captcha|security code|verification code|i agree|i certify|by submitting/i).count())return 'review required';
 const submit=page.getByRole('button',{name:'Submit application',exact:true});
 if(await submit.count()!==1||!await submit.isEnabled()||page.url()!==job.url)return 'review required';
 if(!await claim(job.board,String(job.id)))return 'duplicate or unapproved';
 await submit.click();
 await page.getByText(/application (has been )?(submitted|received)|thank you for applying|security code|verification code/i).first().waitFor({timeout:15000}).catch(()=>{});
 const body=await page.locator('body').innerText();
 if(/security code|verification code|confirm you.re a human/i.test(body))return 'verification required';
 return /application (has been )?(submitted|received)|thank you for applying/i.test(body)?'confirmed':'unknown, do not retry';
}
