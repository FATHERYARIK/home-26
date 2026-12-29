import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir:'./tests',testMatch:['**/tech.spec.js','**/release16.spec.js','**/navigation16.spec.js','**/bath16.spec.js'],timeout:45000,workers:1,
  use:{baseURL:process.env.VIEWER_BASE_URL||'http://127.0.0.1:5173',headless:true,
    launchOptions:{executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']},
    screenshot:'only-on-failure'},
});
