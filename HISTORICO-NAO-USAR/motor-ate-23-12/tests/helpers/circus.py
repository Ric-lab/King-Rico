"""Approved table shared by UI assertions; economy gates live in the audit tests."""
import json, subprocess
PAYS=json.loads(subprocess.check_output(['node','-p','JSON.stringify(require("./cloud/circus-profile.cjs").PAYS_V7)'],text=True))
LINE_MULTS=json.loads(subprocess.check_output(['node','-p','JSON.stringify(require("./cloud/circus-profile.cjs").LINE_MULTS_V7)'],text=True))
def br_money(value):
    return f'{value:,.2f}'.replace(',','_').replace('.',',').replace('_','.')

WEIGHTS=json.loads(subprocess.check_output(['node','-p','JSON.stringify(require("./cloud/circus-profile.cjs").WEIGHTS_V8)'],text=True))
def draws_for_grid(grid):
    result=[.99] # Skip the v6/v7 villain draw.
    for symbol in grid:
        if symbol==5:result.append(.1)
        elif symbol==11:result.append(0)
        else:
            assert WEIGHTS[symbol]>0,f'Inactive symbol {symbol}'
            result.extend([.99,(sum(WEIGHTS[:symbol])+WEIGHTS[symbol]/2)/sum(WEIGHTS)])
    if 11 in grid:
        # v8 replaces raw singles, then chooses one real trio in their first row.
        result.extend([.5]*grid.count(11)+[(grid.index(11)//3+.5)/8])
    return result
