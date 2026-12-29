import openpyxl, datetime as dt, sys
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.comments import Comment
OUT=sys.argv[1]; AMT=float(sys.argv[2]) if len(sys.argv)>2 else 5500000
def A(size=12,**k): return Font(name='Arial',size=size,**k)
def M(size=12,**k): return Font(name='Nirmala UI',size=size,**k)
BLUE=dict(color='0000FF',bold=True); YEL=PatternFill('solid',fgColor='FFFF00'); GREY=PatternFill('solid',fgColor='D9D9D9')
INR='#,##0;-#,##0;""'
wb=openpyxl.Workbook(); ws=wb.active; ws.title='HBA Calculator'
rt=wb.create_sheet('Rates')
# ---------------- Rates ----------------
rt['A1']='House Building Advance – interest rate slabs'; rt['A1'].font=A(14,bold=True)
rt['A2']='Source: Finance Dept GR No. घबांअ-2023/प्र.क्र.31/2023/विनियम, dated 01.03.2024, para 9 (rate of the financial year of sanction, on the whole advance)'; rt['A2'].font=M(10,italic=True)
for j,h in enumerate(['Advance from (Rs.)','Advance up to (Rs.)','Interest rate p.a.']): c=rt.cell(4,j+1,h); c.font=A(bold=True); c.fill=GREY
for i,(lo,hi,r) in enumerate([(0,2499999,0.079),(2500000,6999999,0.089),(7000000,10000000,0.099)]):
    for j,v in enumerate((lo,hi,r)): c=rt.cell(5+i,j+1,v); c.font=A(**BLUE); c.number_format='0.00%' if j==2 else '#,##0'
rt['A9']='Repayment pattern (GR 01.03.2024, para 3(अ))'; rt['A9'].font=A(bold=True)
for j,h in enumerate(['Category','Max instalments','Principal instalments','Interest instalments']): c=rt.cell(10,j+1,h); c.font=A(bold=True); c.fill=GREY
cats=[('अ/इ/फ – construction on own land, loan repayment, old house',240,192,48),('ब/क/ड – land purchase, extension, repairs',96,72,24)]
for i,row in enumerate(cats):
    for j,v in enumerate(row): c=rt.cell(11+i,j+1,v); c.font=A(**BLUE) if j else M()
rt['A14']='Interest method: simple interest from the date each instalment of the advance is paid, on the balance outstanding at the end of each month (Finance Dept circular No. अवग्रम-1099/प्र.क्र.44/99/विनियम dated 05.05.2000, as referred to in GR 01.03.2024; text of the circular not available here – confirm with the accounts branch).'
rt['A14'].font=M(10,italic=True); rt['A14'].alignment=Alignment(wrap_text=True); rt.merge_cells('A14:D14'); rt.row_dimensions[14].height=60
for col,w in zip('ABCD',(58,18,22,20)): rt.column_dimensions[col].width=w
# ---------------- Calculator ----------------
ws['A1']='House Building Advance – instalment calculator'; ws['A1'].font=A(15,bold=True)
ws['A2']='Fill only the yellow cells. Example values are shown; replace them with your own. Everything else is calculated.'; ws['A2'].font=A(10,italic=True)
X={}  # key -> cell ref
def inp(r,key,label,val,fmt,font=None):
    ws.cell(r,1,label).font=A(); c=ws.cell(r,2,val); c.font=(font or A)(13,**BLUE); c.fill=YEL; c.number_format=fmt; X[key]=f'$B${r}'
ws['A3']='Inputs'; ws['A3'].font=A(13,bold=True)
inp(4,'L','Advance amount sanctioned (Rs.)',AMT,'#,##0')
inp(5,'S','First recovery month',dt.date(2027,1,1),'mmm yyyy')
inp(6,'CAT','Category',cats[0][0],'@',M)
inp(7,'NIN','Total instalments (blank = up to retirement)',None,'0')
inp(8,'PIN','Principal instalments (blank = as per GR ratio)',None,'0')
inp(9,'DOJ','Date of joining service',dt.date(2015,1,1),'dd-mm-yyyy')
inp(10,'DOR','Date of retirement',dt.date(2043,2,28),'dd-mm-yyyy')
inp(11,'XTRA','Extra principal paid every month (Rs., optional)',None,'#,##0')
dv=DataValidation(type='list',formula1="=Rates!$A$11:$A$12"); ws.add_data_validation(dv); dv.add('B6')
dv2=DataValidation(type='decimal',operator='between',formula1='1',formula2='10000000',error='Advance must be up to Rs. 1 crore'); ws.add_data_validation(dv2); dv2.add('B4')
ws['B5'].comment=Comment('GR 01.03.2024: recovery starts from the month after the advance (or its first instalment) is paid.','HBA')
ws['B7'].comment=Comment('Leave blank: instalments run up to the retirement month, within 240 (अ/इ/फ) or 96 (ब/क/ड).','HBA')
# disbursement table
ws['A13']='Instalments of the advance received (enter date and amount)'; ws['A13'].font=A(13,bold=True)
for j,h in enumerate(['Instalment','Date received','Amount (Rs.)','Share','Month key']): c=ws.cell(14,j+1,h); c.font=A(bold=True); c.fill=GREY
DIS=[('1st – after mortgage deed (B-2)',dt.date(2027,1,1),0.30),('2nd – plinth level',dt.date(2027,6,1),0.40),('3rd – roof level',dt.date(2027,12,1),0.30)]
for i,(l,d,sh) in enumerate(DIS):
    r=15+i; ws.cell(r,1,l).font=M()
    c=ws.cell(r,2,d); c.font=A(13,**BLUE); c.fill=YEL; c.number_format='dd-mm-yyyy'
    c=ws.cell(r,3,f'=ROUND({X["L"]}*{sh},0)' if True else None); c.font=A(13,**BLUE); c.fill=YEL; c.number_format='#,##0'
    ws.cell(r,4,f'=IF({X["L"]}=0,"",C{r}/{X["L"]})').number_format='0%'
    ws.cell(r,5,f'=IF(B{r}="",0,YEAR(B{r})*12+MONTH(B{r}))').font=A(9,color='808080')
ws['A18']='Total received'; ws['A18'].font=A(bold=True); ws['C18']='=SUM(C15:C17)'; ws['C18'].number_format='#,##0'; ws['C18'].font=A(bold=True)
ws['A19']='Dates of the 2nd and 3rd instalments are examples – replace them when known. Amounts follow the B-2 deed (30% / 40% / 30%); type over them if different.'; ws['A19'].font=A(9,italic=True)
DK='$E$15:$E$17'; DA='$C$15:$C$17'
# results
H0=60; F0=H0+1; LAST=H0+300
ws['A21']='Results'; ws['A21'].font=A(13,bold=True)
SK=f'(YEAR({X["S"]})*12+MONTH({X["S"]}))'
res=[('R','Interest rate p.a. (automatic)',f'=INDEX(Rates!$C$5:$C$7,MATCH({X["L"]},Rates!$A$5:$A$7,1))','0.00%',True),
('MAXN','Maximum instalments for category',f'=INDEX(Rates!$B$11:$B$12,MATCH({X["CAT"]},Rates!$A$11:$A$12,0))','0',False),
('AV','Months available up to retirement',f'=IF({X["DOR"]}<{X["S"]},1,DATEDIF({X["S"]},{X["DOR"]},"m")+1)','0',False),
('N','Instalments planned (total)',None,'0',True),
('P','Principal instalments planned',None,'0',True),
('I','Interest instalments',None,'0',True),
('PI','Principal instalment (Rs.)',None,'#,##0',True),
('PRE','Interest before recovery starts (Rs.)',f'=ROUND(SUMPRODUCT(({DK}>0)*({DK}<{SK})*{DA}*({SK}-{DK}))*{{R}}/12,0)','#,##0',False),
('TI','Total interest (Rs.)',None,'#,##0',True),
('II','Interest instalment (Rs.)',None,'#,##0',True),
('TR','Total repayment (Rs.)',None,'#,##0',True),
('PEND','Principal fully recovered in instalment no.',None,'0',False),
('PE','Last principal instalment',None,'mmm yyyy',True),
('END','Last instalment (recovery ends)',None,'mmm yyyy',True),
('TI0','Total interest without extra payment (Rs.)',None,'#,##0',False),
('SAV','Interest saved by extra payment (Rs.)',None,'#,##0',True),
('MSAV','Months saved by extra payment',None,'0',True),
('SVC','Service completed at first recovery',f'=DATEDIF({X["DOJ"]},{X["S"]},"y")&" years "&DATEDIF({X["DOJ"]},{X["S"]},"ym")&" months"','@',False),
('SVR','Service remaining after first recovery',f'=IF({X["DOR"]}<{X["S"]},"-",DATEDIF({X["S"]},{X["DOR"]},"y")&" years "&DATEDIF({X["S"]},{X["DOR"]},"ym")&" months")','@',False),
('C1','Check: total received = advance sanctioned',None,'@',False),
('C2','Check: recovery ends by retirement',None,'@',False),
('C3','Check: schedule total = total repayment',None,'@',False)]
for i,(k,*_) in enumerate(res): X[k]=f'$B${22+i}'
def fx(s):
    for k in sorted(X,key=len,reverse=True): s=s.replace('{'+k+'}',X[k])
    return s
col=lambda c: f'${c}${F0}:${c}${LAST}'
form={'N':'=MIN(IF({NIN}="",{AV},{NIN}),{MAXN},{AV})',
'P':'=IF({PIN}="",ROUND({N}*INDEX(Rates!$C$11:$C$12,MATCH({CAT},Rates!$A$11:$A$12,0))/{MAXN},0),MAX(1,MIN({PIN},{N}-1)))',
'I':'=MAX(1,{N}-{P})','PI':'=ROUNDUP({L}/{P},0)',
'TI':f'=ROUND({{PRE}}+SUM({col("G")}),0)','II':'=ROUND({TI}/{I},0)','TR':'={L}+{TI}',
'PEND':f'=COUNTIF({col("I")},"<"&{{L}})+1','PE':'=EDATE({S},{PEND}-1)','END':'=EDATE({S},{PEND}+{I}-1)',
'TI0':f'=ROUND({{PRE}}+SUM({col("O")}),0)','SAV':'={TI0}-{TI}','MSAV':f'=(COUNTIF({col("N")},"<"&{{L}})+1)-{{PEND}}',
'C1':'=IF(ROUND($C$18-{L},0)=0,"OK","Instalments received do not add up to the advance")',
'C2':'=IF({DOR}<{S},"Retirement date is before first recovery",IF({END}>{DOR},"Recovery runs past retirement – reduce instalments",IF(AND({NIN}<>"",{NIN}>{AV}),"Too many instalments – limited to retirement","OK")))',
'C3':f'=IF(ROUND(SUM({col("H")})-{{TR}},0)=0,"OK","CHECK")'}
for i,(k,l,f,nf,b) in enumerate(res):
    r=22+i; ws.cell(r,1,l).font=A(bold=b); c=ws.cell(r,2,fx(form.get(k,f))); c.number_format=nf; c.font=A(13 if b else 12,bold=b)
# recovery register summary
R0=22+len(res)+1
ws.cell(R0,1,'Recovery register (enter actual recoveries in column J of the schedule)').font=A(13,bold=True)
reg=[('PDP','Principal recovered so far (Rs.)',f'=SUMIFS({col("J")},{col("C")},"Principal")','#,##0'),
('PDI','Interest recovered so far (Rs.)',f'=SUMIFS({col("J")},{col("C")},"Interest")','#,##0'),
('OSP','Principal outstanding (Rs.)','=$C$18-{PDP}','#,##0'),
('OSI','Interest outstanding (Rs.)','={TI}-{PDI}','#,##0'),
('NPD','Instalments recovered (count)',f'=COUNT({col("J")})','0'),
('NRM','Instalments remaining','={PEND}+{I}-{NPD}','0'),
('DUE','Due up to today as per schedule (Rs.)',f'=SUMIFS({col("H")},{col("B")},"<="&TODAY())','#,##0'),
('ARR','Arrears (due minus recovered; negative = paid ahead) (Rs.)','={DUE}-{PDP}-{PDI}','#,##0;[Red]-#,##0;0')]
for i,(k,*_) in enumerate(reg): X[k]=f'$B${R0+1+i}'
for i,(k,l,f,nf) in enumerate(reg):
    r=R0+1+i; ws.cell(r,1,l).font=A(bold=k in('OSP','OSI','ARR')); c=ws.cell(r,2,fx(f)); c.number_format=nf; c.font=A(13,bold=k in('OSP','OSI','ARR'))
assert R0+1+len(reg) < H0-1
ws.cell(H0-1,1,'Instalment schedule').font=A(13,bold=True)
hdr=['No.','Month','Recovery of','Advance received this month (Rs.)','Principal recovered (Rs.)','Balance at month end (Rs.)','Interest for the month (Rs.)','Instalment due (Rs.)','Cumulative principal (Rs.)','Actually recovered – enter (Rs.)','Extra paid this month – enter (Rs.)','','Base: principal','Base: cumulative','Base: interest']
# fix: base cols are L(12)? use M,N,O? keep: M base principal, N base cumulative, O base interest; F base balance needs col too -> use L for base balance
hdr[11]='Base: balance'
for j,h in enumerate(hdr):
    c=ws.cell(H0,j+1,h); c.font=A(11,bold=True); c.fill=GREY; c.alignment=Alignment(wrap_text=True,vertical='center')
ws.row_dimensions[H0].height=48
S=X['S']; L=X['L']; R=X['R']; PI=X['PI']; XT=X['XTRA']; PEND=X['PEND']; I=X['I']; II=X['II']; TI=X['TI']
for k in range(1,301):
    r=H0+k; p=r-1
    ws.cell(r,1,f'=IF({k}<={PEND}+{I},{k},"")')
    ws.cell(r,2,f'=EDATE({S},{k-1})').number_format='mmm yyyy'
    key=f'(YEAR(B{r})*12+MONTH(B{r}))'
    ws.cell(r,4,(f'=SUMPRODUCT(({DK}>0)*({DK}<={key})*{DA})' if k==1 else f'=SUMPRODUCT(({DK}={key})*{DA})')).number_format=INR
    fp='0' if k==1 else f'F{p}'; ip='0' if k==1 else f'I{p}'
    ws.cell(r,5,f'=IF({ip}>={L},0,MAX(0,MIN({fp}+D{r},{PI}+N({XT})+N(K{r}))))').number_format=INR
    ws.cell(r,6,f'={fp}+D{r}-E{r}').number_format=INR
    ws.cell(r,7,f'=F{r}*{R}/12').number_format='#,##0.00;-#,##0.00;""'
    ws.cell(r,9,f'={ip}+E{r}').number_format=INR
    ws.cell(r,3,f'=IF(E{r}>0,"Principal",IF(AND({k}>{PEND},{k}<={PEND}+{I}),"Interest",""))')
    ws.cell(r,8,f'=IF(E{r}>0,E{r},IF(C{r}="Interest",IF({k}<{PEND}+{I},{II},{TI}-{II}*({I}-1)),""))').number_format=INR
    for c in (10,11):
        cc=ws.cell(r,c); cc.fill=YEL; cc.number_format='#,##0'; cc.font=A(**BLUE)
    # baseline (no extra)
    lp='0' if k==1 else f'L{p}'; np_='0' if k==1 else f'N{p}'
    ws.cell(r,13,f'=IF({np_}>={L},0,MAX(0,MIN({lp}+D{r},{PI})))')
    ws.cell(r,12,f'={lp}+D{r}-M{r}'); ws.cell(r,14,f'={np_}+M{r}'); ws.cell(r,15,f'=L{r}*{R}/12')
    for c in range(1,10): 
        if ws.cell(r,c).font.name!='Arial' or True: ws.cell(r,c).font=A(11)
for c in 'LMNO': ws.column_dimensions[c].hidden=True
from openpyxl.formatting.rule import FormulaRule
ws.conditional_formatting.add(f'B{F0}:B{LAST}',FormulaRule(formula=[f'$A{F0}=""'],font=Font(color='FFFFFF')))
ws.freeze_panes=f'C{F0}'
for c,w in zip('ABCDEFGHIJK',(52,18,13,18,17,18,17,16,18,18,18)): ws.column_dimensions[c].width=w
# fix interest-phase start: principal last row = PEND, interest rows PEND+1..PEND+I
exec(open('letters.py').read())
wb.save(OUT)
