import openpyxl, datetime as dt, sys
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.comments import Comment
amt=float(sys.argv[2]) if len(sys.argv)>2 else 5500000
wb=openpyxl.Workbook(); ws=wb.active; ws.title='HBA Calculator'; rt=wb.create_sheet('Rates')
def A(size=12,**k): return Font(name='Arial',size=size,**k)
BLUE=A(color='0000FF',bold=True,size=13); YEL=PatternFill('solid',fgColor='FFFF00'); GREY=PatternFill('solid',fgColor='D9D9D9')
# Rates sheet
rt['A1']='House Building Advance – interest rate slabs'; rt['A1'].font=A(bold=True,size=12)
rt['A2']='Source: Finance Dept GR No. घबांअ-2023/प्र.क्र.31/2023/विनियम, dated 01.03.2024, para 9 (rate of the financial year of sanction)'; rt['A2'].font=A(italic=True,size=9)
for j,h in enumerate(['Advance from (Rs.)','Advance up to (Rs.)','Interest rate p.a.']): c=rt.cell(4,j+1,h); c.font=A(bold=True); c.fill=GREY
for i,(lo,hi,r) in enumerate([(0,2499999,0.079),(2500000,6999999,0.089),(7000000,10000000,0.099)]):
    for j,v in enumerate((lo,hi,r)):
        c=rt.cell(5+i,j+1,v); c.font=BLUE; c.number_format='0.00%' if j==2 else '#,##0'
rt['A9']='Repayment pattern (GR 01.03.2024, para 3(अ))'; rt['A9'].font=A(bold=True)
for j,h in enumerate(['Category','Max instalments','Principal instalments','Interest instalments']): c=rt.cell(10,j+1,h); c.font=A(bold=True); c.fill=GREY
cats=[('अ/इ/फ – construction on own land, loan repayment, old house',240,192,48),('ब/क/ड – land purchase, extension, repairs',96,72,24)]
for i,row in enumerate(cats):
    for j,v in enumerate(row): c=rt.cell(11+i,j+1,v); c.font=BLUE if j else A()
for col,w in zip('ABCD',(58,18,22,20)): rt.column_dimensions[col].width=w
# Calculator
ws['A1']='House Building Advance – instalment calculator'; ws['A1'].font=A(bold=True,size=15)
ws['A2']='Fill only the yellow cells (B4 to B10). Example values are shown; replace them with your own. Everything else is calculated.'; ws['A2'].font=A(italic=True,size=9)
inp=[('Advance amount (Rs.)',amt,'#,##0'),('First instalment month',dt.date(2027,1,1),'mmm yyyy'),
 ('Category',cats[0][0],'@'),('Total instalments (blank = up to retirement)',None,'0'),('Principal instalments (blank = as per GR ratio)',None,'0'),
 ('Date of joining service',dt.date(2015,1,1),'dd-mm-yyyy'),('Date of retirement',dt.date(2043,2,28),'dd-mm-yyyy')]
for i,(l,v,f) in enumerate(inp):
    r=4+i; ws.cell(r,1,l).font=A(); c=ws.cell(r,2,v); c.font=BLUE; c.fill=YEL; c.number_format=f
dv=DataValidation(type='list',formula1="=Rates!$A$11:$A$12",allow_blank=False); ws.add_data_validation(dv); dv.add('B6')
dv2=DataValidation(type='decimal',operator='between',formula1='1',formula2='10000000',error='Advance must be up to Rs. 1 crore'); ws.add_data_validation(dv2); dv2.add('B4')
ws['B7'].comment=Comment('Leave blank: instalments run up to the retirement month (B10), within 240 (अ/इ/फ) or 96 (ब/क/ड). GR 01.03.2024, para 3: recovery must end before retirement.','HBA')
H=31; f0=H+1; last=H+240
out=[('Interest rate p.a. (automatic)','=INDEX(Rates!$C$5:$C$7,MATCH(B4,Rates!$A$5:$A$7,1))','0.00%'),
 ('Maximum instalments for category','=INDEX(Rates!$B$11:$B$12,MATCH(B6,Rates!$A$11:$A$12,0))','0'),
 ('Months available up to retirement (from first instalment)','=IF(B10<B5,1,DATEDIF(B5,B10,"m")+1)','0'),
 ('Instalments used','=MIN(IF(B7="",B15,B7),B14,B15)','0'),
 ('Principal instalments','=IF(B8="",ROUND(B16*INDEX(Rates!$C$11:$C$12,MATCH(B6,Rates!$A$11:$A$12,0))/B14,0),MIN(B8,B16-1))','0'),
 ('Interest instalments','=B16-B17','0'),
 ('Principal instalment (Rs.)','=ROUND(B4/B17,0)','#,##0'),
 ('Total interest (Rs.)',f'=ROUND(SUM(G{f0}:G{last}),0)','#,##0'),
 ('Interest instalment (Rs.)','=IF(B18>0,ROUND(B20/B18,0),0)','#,##0'),
 ('Total repayment (Rs.)','=B4+B20','#,##0'),
 ('Last principal instalment','=EDATE(B5,B17-1)','mmm yyyy'),
 ('Last instalment (recovery ends)','=EDATE(B5,B16-1)','mmm yyyy'),
 ('Service completed on first instalment','=DATEDIF(B9,B5,"y")&" years "&DATEDIF(B9,B5,"ym")&" months"','@'),
 ('Service remaining after first instalment','=DATEDIF(B5,B10,"y")&" years "&DATEDIF(B5,B10,"ym")&" months"','@'),
 ('Check: recovery ends before retirement','=IF(B10<B5,"Retirement date is before first instalment",IF(AND(B7<>"",B7>B15),"Too many instalments – exceeds retirement","OK"))','@'),
 ('Check: schedule total = total repayment',f'=IF(ROUND(SUM(E{f0}:E{last})-B22,0)=0,"OK","CHECK")','@')]
for i,(l,f,nf) in enumerate(out):
    r=13+i; ws.cell(r,1,l).font=A(); c=ws.cell(r,2,f); c.font=A(bold=r in(13,16,17,18,19,20,21,22,24),size=13 if r in(13,19,21,24) else 12); ws.cell(r,1).font=A(bold=r in(13,19,21,24)); c.number_format=nf
ws['A12']='Results'; ws['A12'].font=A(bold=True); ws['A3']='Inputs'; ws['A3'].font=A(bold=True)
ws['A30']='Instalment schedule'; ws['A30'].font=A(bold=True)
for j,h in enumerate(['No.','Month','Recovery of','Opening balance (Rs.)','Instalment (Rs.)','Closing balance (Rs.)','Interest for the month (Rs.)']):
    c=ws.cell(H,j+1,h); c.font=A(bold=True); c.fill=GREY; c.alignment=Alignment(wrap_text=True,vertical='center')
for k in range(1,241):
    r=H+k; K=f'(ROW()-{H})'
    ws.cell(r,1,f'=IF({K}<=$B$16,{K},"")').number_format='0'
    ws.cell(r,2,f'=IF(A{r}="","",EDATE($B$5,A{r}-1))').number_format='mmm yyyy'
    ws.cell(r,3,f'=IF(A{r}="","",IF(A{r}<=$B$17,"Principal","Interest"))')
    ws.cell(r,4,f'=IF(A{r}="","",IF(A{r}<=$B$17,'+('$B$4' if k==1 else f'F{r-1}')+',""))').number_format='#,##0'
    ws.cell(r,5,f'=IF(A{r}="","",IF(A{r}<$B$17,$B$19,IF(A{r}=$B$17,D{r},IF(A{r}<$B$16,$B$21,$B$20-$B$21*($B$18-1)))))').number_format='#,##0'
    ws.cell(r,6,f'=IF(D{r}="","",D{r}-E{r})').number_format='#,##0'
    ws.cell(r,7,f'=IF(D{r}="","",D{r}*$B$13/12)').number_format='#,##0.00'
    for c in range(1,8): ws.cell(r,c).font=A()
ws.freeze_panes=f'A{f0}'
for col,w in zip('ABCDEFG',(58,20,14,20,18,20,22)): ws.column_dimensions[col].width=w
exec(open('ext.py').read())
wb.save(sys.argv[1])
