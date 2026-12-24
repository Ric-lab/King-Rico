"""Jogo atual nos testes de tela: tabela aprovada, giro montado e o salvo do aparelho."""
import json,re,subprocess
from itertools import product
PAYS,LINE_MULTS=json.loads(subprocess.check_output(['node','-p','{const c=require("./cloud/circus-profile.cjs");JSON.stringify([c.PAYS,c.LINE_MULTS])}'],text=True))
LINES=[[0,1,2],[3,4,5],[6,7,8],[0,4,8],[2,4,6],[0,3,6],[1,4,7],[2,5,8]]
CASH=[0,2,6,8,10]
SAVE='kingRico.cascata.v1'
def br_money(value):
    return f'{value:,.2f}'.replace(',','_').replace('.',',').replace('_','.')
def paid(grid,special=False):
    return [i for i,line in enumerate(LINES) if len({grid[c] for c in line})==1 and (grid[line[0]] in CASH or special and grid[line[0]] in (5,11))]
def refill(grid):
    """Peças que caem depois da trinca sem abrir outra, na ordem em que o jogo as pede."""
    won=paid(grid,True);gone={c for i in won for c in LINES[i]}
    # Trincas que se cruzam (SUPER, MEGA e MAX) explodem a grade inteira.
    if any(grid[LINES[a][0]] not in (5,11) and set(LINES[a])&set(LINES[b]) for a in won for b in won if a<b):gone=set(range(9))
    for new in product(CASH,repeat=len(gone)):
        queue=list(new);after=list(grid)
        for col in range(3):
            kept=[grid[c] for c in (6+col,3+col,col) if c not in gone]
            for c in (6+col,3+col,col):after[c]=kept.pop(0) if kept else queue.pop(0)
        if not paid(after):return list(new)
    raise AssertionError(('Sem reposição calma',grid))
def force(page,**scene):
    """Monta só o próximo giro: grid, refill, spinX, villain, shields, shots, luck."""
    if 'grid' in scene:scene.setdefault('refill',refill(scene['grid']))
    page.evaluate('scene=>{window.KingRicoForce=scene}',scene)
def edit_save(page,code):
    """Mexe no salvo de teste (s = salvo, park, p = jogador); recarregue a página depois."""
    page.evaluate('''([key,code])=>{const s=JSON.parse(localStorage.getItem(key)),p=s.records.find(([k])=>k==='players/preview')[1];new Function('s','park','p',code)(s,s.park,p);localStorage.setItem(key,JSON.stringify(s));}''',[SAVE,code])
def veterano(page):
    """Antes de abrir: jogador que já passou pelo começo cheio e pelas aulas, com os contadores em zero."""
    page.add_init_script("try{if(!localStorage.getItem('%s'))localStorage.setItem('%s',JSON.stringify({records:[],park:{spins:0,wheel:null,comecoCheio:true,aula:2}}));}catch{}"%(SAVE,SAVE))
def pick(page,label):
    page.evaluate('KingRicoPreviewPicker()')
    # Botão sem figura leva um sinal antes do nome.
    page.locator('#kr-preview-picker button').filter(has_text=re.compile(r'^\W*'+re.escape(label)+'$')).click()
def settled(page,timeout=25000):
    page.wait_for_function('!__fc.state.spinning&&!__fc.cloudBusy()&&!__fc.state.balPending&&!__fc._cfRun&&!__fc._parkMeterBusy',timeout=timeout)
