M=lambda size=12,**k: Font(name='Nirmala UI',size=size,**k)
def dev(x):
    f=x
    for d,m in zip('0123456789','०१२३४५६७८९'): f=f'SUBSTITUTE({f},"{d}","{m}")'
    return f
dt8=lambda ref: dev(f'TEXT({ref},"dd.mm.yyyy")')
# ---------- Details sheet ----------
de=wb.create_sheet('Details',1)
de['A1']='पत्रासाठी तपशील (पिवळे रकाने भरा)'; de['A1'].font=M(15,bold=True)
D=[('कर्मचाऱ्याचे पूर्ण नाव','अभिषेक माणिकराव वसू'),('पत्रातील छोटे नाव','अभिषेक वसू'),('पदनाम','सहायक कक्ष अधिकारी'),
('विभाग','विधि व न्याय विभाग'),('कार्यालयाचा पत्ता','मंत्रालय, मुंबई ४०००३२'),
('मौजे (गाव)','शिंदी खुर्द'),('तालुका','चांदूर बाजार'),('जिल्हा','अमरावती'),('जमिनीचा प्रकार (वाक्यात)','वडिलोपार्जित शेतामध्ये'),
('दुय्यम निबंधक कार्यालय','चांदूर बाजार, जि. अमरावती'),
('मंजुरी ज्ञापन क्रमांक','घबांअ-१२२६/प्र.क्र.१०१/का.०५'),('मंजुरी ज्ञापन दिनांक',dt.date(2026,12,17)),
('पत्र क्रमांक','घबांअ- २०२६/प्र.क्र.१०४ /२-अ'),('पत्र दिनांक',dt.date(2026,12,28)),
('स्वाक्षरीकर्त्याचे नाव','स.द.खेडेकर'),('स्वाक्षरीकर्त्याचे पदनाम','सह सचिव, विधि व न्याय विभाग'),
('कार्यालय – ओळ १','महाराष्ट्र शासन'),('कार्यालय – ओळ २','विधि व न्याय विभाग, मंत्रालय'),
('कार्यालय – ओळ ३','५ वा मजला (मुख्य), हुतात्मा राजगुरु चौक, मादाम कामा मार्ग'),('कार्यालय – ओळ ४','मुंबई-४०० ०३२'),
('दूरध्वनी','०२२-२२०२८५००'),('ई-मेल','ljd-desk2a@mah.gov.in')]
R={}
for i,(l,v) in enumerate(D):
    r=3+i; de.cell(r,1,l).font=M(12); c=de.cell(r,2,v); c.font=M(13,bold=True,color='0000FF'); c.fill=YEL
    if isinstance(v,dt.date): c.number_format='dd.mm.yyyy'
    R[l]=f"Details!$B${r}"
de.column_dimensions['A'].width=34; de.column_dimensions['B'].width=70
de['A27']='टीप: हे तपशील दि. 28.12.2026 च्या पत्राप्रमाणे भरून ठेवले आहेत; नवीन प्रकरणासाठी बदला.'; de['A27'].font=M(10,italic=True)
g=lambda l: R[l]
# ---------- B-2 entries ----------
b2=wb.create_sheet('B-2 Entries',2)
b2['A1']='B-2 गहाणखतात भरायच्या नोंदी (आपोआप)'; b2['A1'].font=M(15,bold=True)
b2['A2']='Values for the blanks in Clause 1 of Form B-2 – taken from the HBA Calculator sheet.'; b2['A2'].font=A(10,italic=True)
C="'HBA Calculator'!"
E2=[('Loan amount (Rs.)',f'={C}B4','#,##0'),
('Principal – repayment period',f'=INT({C}B17/12)&" years "&MOD({C}B17,12)&" months ("&{C}B17&" months)"','@'),
('Principal – number of equal monthly instalments',f'={C}B17','0'),
('Principal – amount of each instalment (Rs.)',f'={C}B19','#,##0'),
('Principal – last instalment (Rs.)',f'={C}B4-{C}B19*({C}B17-1)','#,##0'),
('First instalment – month and year',f'=TEXT({C}B5,"mmmm yyyy")','@'),
('Interest – rate per cent per annum',f'=TEXT({C}B13*100,"0.00")','@'),
('Interest – further period after principal',f'=INT({C}B18/12)&" years "&MOD({C}B18,12)&" months ("&{C}B18&" months)"','@'),
('Interest – number of equal monthly instalments',f'={C}B18','0'),
('Interest – amount of each instalment (Rs.)',f'={C}B21','#,##0'),
('Interest – last instalment (Rs.)',f'={C}B20-{C}B21*({C}B18-1)','#,##0'),
('Total interest (Rs.)',f'={C}B20','#,##0'),
('Total repayment period',f'=INT({C}B16/12)&" years "&MOD({C}B16,12)&" months ("&{C}B16&" months)"','@'),
('Recovery ends (last instalment)',f'=TEXT({C}B24,"mmmm yyyy")','@'),
('Mouza / Taluka / District (Schedule)',f'={g("मौजे (गाव)")}&", ता. "&{g("तालुका")}&", जि. "&{g("जिल्हा")}','@'),
('Registration Sub-District',f'={g("दुय्यम निबंधक कार्यालय")}','@')]
for i,(l,f,nf) in enumerate(E2):
    r=4+i; b2.cell(r,1,l).font=A(12); c=b2.cell(r,2,f); c.font=Font(name='Nirmala UI',size=13,bold=True); c.number_format=nf
b2.column_dimensions['A'].width=52; b2.column_dimensions['B'].width=48
b2['A21']='Interest is worked out on the balance of principal each month (simple interest). Check with the accounts branch against Finance Dept circular dated 05.05.2000 before entering in the deed.'
b2['A21'].font=A(10,italic=True); b2['A21'].alignment=Alignment(wrap_text=True); b2.merge_cells('A21:B21'); b2.row_dimensions[21].height=34
# ---------- Letter ----------
lt=wb.create_sheet('Letter',3)
lt.column_dimensions['A'].width=50; lt.column_dimensions['B'].width=50
full=f'"श्री. "&{g("कर्मचाऱ्याचे पूर्ण नाव")}'; short=f'"श्री. "&{g("पत्रातील छोटे नाव")}'; desig=g('पदनाम')
L=[ # (formula, style, merged, height)
 (f'={g("कार्यालय – ओळ १")}','c',22),(f'={g("कार्यालय – ओळ २")}','c',22),(f'={g("कार्यालय – ओळ ३")}','c',22),(f'={g("कार्यालय – ओळ ४")}','c',22),
 ('SPLIT',f'="दूरध्वनी क्रमांक: "&{g("दूरध्वनी")}',f'="Email: "&{g("ई-मेल")}'),
 ('SPLIT',f'="क्रमांक :"&{g("पत्र क्रमांक")}',f'="दिनांक : "&{dt8(g("पत्र दिनांक"))}'),
 ('','l',10),('="प्रति,"','l',20),('="सह. दुय्यम निबंधक,"','l',20),(f'={g("दुय्यम निबंधक कार्यालय")}&"."','l',20),
 (f'="("&{short}&", "&{desig}&" यांच्या मार्फत)"','l',20),('','l',10),
 ('="           विषय:-  गहाणखत पंजीबध्द करुन देणेबाबत."','b',22),
 (f'="           संदर्भ:-  १) "&{g("विभाग")}&"ाचे शासन ज्ञापन क्र."&{g("मंजुरी ज्ञापन क्रमांक")}&" दि."&{dt8(g("मंजुरी ज्ञापन दिनांक"))}','l',40),
 ('','l',10),('="महोदय,"','l',20),
 (f'="          "&{g("विभाग")}&", मंत्रालय येथे कार्यरत असणारे, "&{full}&", यांना संदर्भांकीत क्र.१ वरील दिनांक "&{dt8(g("मंजुरी ज्ञापन दिनांक"))}&" च्या ज्ञापनान्वये मौजे "&{g("मौजे (गाव)")}&", ता. "&{g("तालुका")}&", जि."&{g("जिल्हा")}&" येथील स्वत:च्या "&{g("जमिनीचा प्रकार (वाक्यात)")}&" घराचे बांधकाम करण्यासाठी घरबांधणी अग्रिमासाठी निधी वितरित करण्यास मंजूरी देण्यात आलेली आहे."','l',62),
 (f'="०२.       मुंबई वित्तीय नियम, १९५९ मधील तरतूदीनुसार मंजूर घरबांधणी अग्रिम रकमेच्या ३० टक्के इतकी रक्कम अर्जदाराने शासकीय कर्मचाऱ्याच्या मालकीच्या जमिनीसह त्यावर बांधल्या जाणाऱ्या घराचे \'B-2\' या नमुन्यातील गहाणपत्र शासनाच्या बाजूने करुन दिल्यावर देय असेल त्यामुळे "&{full}&", "&{desig}&" यांनी जमीनसह त्यावर बांधलेले घर शासनाकडे गहाण ठेवणे गरजेचे असून यासंदर्भात आपल्या कार्यालयात गहाणखत दस्त नोंदणी करावयाचा आहे. सदर दस्त मा. राज्यपाल, महाराष्ट्र राज्य यांचे वतीने निम्नस्वाक्षरीकार यांनी निष्पादित केलेला आहे."','l',96),
 (f'="०३.       भारतीय नोंदणी अधिनियम, १९०८ मधील कलम ८८ नुसार निम्नस्वाक्षरीकार यांनी नोंदणी अधिकाऱ्यासमोर दस्त नोंदणी साठी उपस्थित राहण्यापासून सूट आहे. त्यानुषंगाने "&{short}&", "&{desig}&" यांच्या मालमत्तेचे (जमीनसह घराचे) विहित नमुन्यातील गहाणखत दस्त पंजीबध्द करुन द्यावे, ही विनंती."','l',62),
 ('','l',30),(f'="("&{g("स्वाक्षरीकर्त्याचे नाव")}&")"','r',20),(f'={g("स्वाक्षरीकर्त्याचे पदनाम")}','r',20),('','l',10),
 ('="प्रत ,"','l',20),
 (f'="१) "&{short}&", "&{desig}&", "&{g("विभाग")}&", "&{g("कार्यालयाचा पत्ता")}','l',22),
 ('="          आपणास कळविण्यात येते की, आपण जमीनसह घर गहाण ठेवण्याकरीता विहित नमुन्यातील गहाणखत पंजीबध्द करुन  शासनास तात्काळ सादर करावे. तसेच,  रक्कम घेतल्यानंतर अग्रिम ज्या कारणास्तव मंजूर केले त्याच कारणासाठी खर्च केले आहे, याबाबतचे पुरावे सादर करावेत."','l',60),
 ('="२) निवडनस्ती"','l',20)]
r=1
for item in L:
    if item[0]=='SPLIT':
        a=lt.cell(r,1,item[1]); b=lt.cell(r,2,item[2]); a.font=M(12); b.font=M(12); b.alignment=Alignment(horizontal='right')
        lt.row_dimensions[r].height=22
    else:
        f,st,h=item
        c=lt.cell(r,1,f if f else None); lt.merge_cells(start_row=r,start_column=1,end_row=r,end_column=2)
        c.font=M(12,bold=(st=='b' or (st=='c' and r<=2)))
        c.alignment=Alignment(horizontal={'c':'center','r':'right'}.get(st,'justify' if h>=40 else 'left'),wrap_text=True,vertical='top')
        lt.row_dimensions[r].height=h
    r+=1
lt.page_setup.paperSize=lt.PAPERSIZE_A4; lt.page_setup.fitToWidth=1; lt.page_setup.fitToHeight=1; lt.sheet_properties.pageSetUpPr.fitToPage=True
lt.page_margins.left=lt.page_margins.right=0.6; lt.print_area=f'A1:B{r-1}'
