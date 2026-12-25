const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
 const opts={headless:true};
 const browser=await chromium.launch(opts);
 const page=await browser.newPage();
 let errors=[];
 page.on('pageerror',e=>errors.push(String(e).slice(0,170)));
 async function open(url,selector){errors=[];const resp=await page.goto(url,{waitUntil:'domcontentloaded',timeout:30000});assert.equal(resp.status(),200);await page.locator(selector).first().waitFor({timeout:10000});await page.waitForTimeout(300);}
 const domain=process.argv[2]||'canary';
 const learning=domain==='canary'?'https://learning-theory-games-canary.ifost.workers.dev':'https://learning-theory.arithmetic.guru';
 const p3=domain==='canary'?'https://p3-recommendation-canary.ifost.workers.dev':'https://p3.symmachus.org';
 const gen=domain==='canary'?'https://genetics-calculators-canary.ifost.workers.dev':'https://genes.arithmetic.guru';
 try {
 for(const [name,selector] of [['vapnik-chervonenkis-game.html','#gameCanvas'],['rademacher-calculator.html','#complexityChart'],['overfitting-explorer.html','#fittingChart'],['padic-gibbs-explorer.html','#lossChart'],['cn2_learning_game.html','#select-rule'],['network-analysis-playground.html','#networkCanvas']]){
  await open(learning+'/'+name,selector);
  if(name.startsWith('vapnik')){await page.locator('#circleBtn').click();await page.locator('#gameCanvas').click({position:{x:50,y:50}})}
  if(name.startsWith('rademacher'))assert.equal(await page.evaluate(()=>typeof Chart),'function');
  if(name.startsWith('overfitting')||name.startsWith('padic'))assert.equal(await page.evaluate(()=>typeof Chart),'function');
  assert.deepEqual(errors,[], name);
  console.log(name, 'browser entry and UI ready');
 }
 await open(p3+'/', '#graphCanvas');
 const input=page.locator('#movieRows input').first(); await input.fill('Toy Story (1995)');
 const row=page.locator('#movieRows .movie-row').first(); await row.locator('button').click();
 await page.waitForFunction(()=>Number(document.querySelector('#movieMetric').textContent)>0);
 await page.locator('#startWalkButton').click(); await page.waitForFunction(()=>Number(document.querySelector('#walkMetric').textContent)>0,null,{timeout:12000});
 await page.locator('#stopWalkButton').click(); assert.deepEqual(errors,[]);console.log('P3: MovieLens addition and random walk passed');
 }finally{await browser.close()}
})().catch(e=>{console.log(String(e));process.exitCode=1});
