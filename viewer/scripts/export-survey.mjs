import {chromium} from '@playwright/test';
import {readFile,copyFile} from 'node:fs/promises';
const dir=new URL('../../projects/kv26_measurements/',import.meta.url),browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
const page=await browser.newPage();await page.setContent(await readFile(new URL('index.html',dir),'utf8'));
await page.pdf({path:new URL('survey.pdf',dir).pathname,printBackground:true,preferCSSPageSize:true});await copyFile(new URL('survey.pdf',dir),new URL('../public/measurements/survey.pdf',import.meta.url));
await page.setViewportSize({width:1000,height:1000});await page.emulateMedia({media:'screen'});await page.locator('#room-4 .drawing').screenshot({path:new URL('preview-bedroom.png',dir).pathname});
await browser.close();console.log('Survey PDF and preview ready');
