// Smoke test generated JS with stub controls, no browser dependencies.
const fs=require('node:fs'), assert=require('node:assert/strict')
const controls={width:{value:20},model:{value:0},filter:{selectedIndex:0},pick:{value:41},stats:{},detail:{},band:{},bars:{},rule:{}}
const document={getElementById:id=>controls[id]}
const script=fs.readFileSync(process.argv[2]||__dirname+'/OncoLens.html','utf8').split('<script>')[1].split('</script>')[0]
eval(script)
function check(width,model,expected){
 controls.width.value=width
 controls.model.value=model
 controls.width.oninput()
 assert.deepEqual([...controls.stats.innerHTML.matchAll(/class=big>(\d+)/g)].map(m=>+m[1]),expected)
}
assert.equal(controls.pick.innerHTML.match(/<option/g).length,8)
assert.match(controls.detail.innerHTML,/malignant/)
check(20,0,[6,39,0,20])
check(0,0,[17,0,3,0])
check(0,2,[14,0,1,0])
check(0,3,[16,0,6,0])
check(0,4,[25,0,14,0])
check(50,0,[0,569,0,212])
console.log('Dashboard checks passed')
