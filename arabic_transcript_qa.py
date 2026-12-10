"""Arabic narration QC: preserve meaningful letter/word differences; never autoapprove."""
import unicodedata,re,difflib,json,pathlib,sys
MAX_CHARS=50000
MAX_WORDS=1000
def tokens(text):
    if not isinstance(text,str) or len(text)>MAX_CHARS:raise ValueError("expected bounded text")
    text="".join(c for c in unicodedata.normalize("NFKC",text) if unicodedata.category(c)!="Mn")
    text=text.replace("\u0640","").translate(str.maketrans({"\u0623":"\u0627","\u0625":"\u0627","\u0622":"\u0627","\u0649":"\u064a"}))
    return re.findall(r"\w+",text.casefold())
CRITICAL=set(tokens("هل خل لا مو ما وش نعم ليس بدون يجب يمكن مستحيل صحيح غلط قبل بعد"))
def assess(script,asr):
    a,b=tokens(script),tokens(asr)
    if not a or not b:raise ValueError("empty script or ASR")
    if max(len(a),len(b))>MAX_WORDS:raise ValueError("word limit exceeded")
    edits=[]
    # Exact edit distance, not similarity score; preserve heh vs kha and negation.
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        new=[i]
        for j,y in enumerate(b,1):new.append(min(row[j]+1,new[-1]+1,row[j-1]+(x!=y)))
        row=new
    for op,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=="equal":continue
        before,after=a[i:j],b[k:l]
        edits.append({"type":op,"expected":before,"recognized":after,"critical":bool(CRITICAL.intersection(before+after) or any(re.search(r"\d",x) for x in before+after))})
    wer=row[-1]/len(a)
    return {"word_error_rate":round(wer,4),"critical_differences":[x for x in edits if x["critical"]],"all_differences":edits,"state":"requires_pronunciation_review" if wer>.08 or any(x["critical"] for x in edits) else "asr_screen_pass_native_listening_required","approved":False}
def selftest():
    assert tokens("هَلْ")!=tokens("خَلّ")
    assert assess("هَلْ المعلومة صحيحة","خل المعلومة صحيحة")["critical_differences"]
    assert assess("لا تعتمد أول إجابة","اعتمد أول إجابة")["critical_differences"]
    assert assess("الذَّكاء الاصطناعي","الذكاء الاصطناعي")["word_error_rate"]==0
    assert not assess("نص صحيح","نص صحيح")["approved"]
    return {"selftest":"PASS","checks":5}
if __name__=="__main__":
    if len(sys.argv)==1:result=selftest()
    else:
        expected=pathlib.Path(sys.argv[1]).read_text(encoding="utf-8-sig")
        actual=json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8-sig"))["transcript"]
        result=assess(expected,actual)
    print(json.dumps(result,ensure_ascii=True,indent=2))


def assess_segments(segments,critical_terms=()):
    """Compare aligned caller-supplied segments and exact token occurrence counts."""
    if not isinstance(segments,(list,tuple)) or not 1<=len(segments)<=100:raise ValueError("invalid segments")
    if not isinstance(critical_terms,(list,tuple)) or len(critical_terms)>100:raise ValueError("invalid terms")
    terms=[]
    for term in critical_terms:
        if not isinstance(term,str) or len(term)>200:raise ValueError("invalid term")
        t=tuple(tokens(term))
        if not t or len(t)>10:raise ValueError("invalid term")
        if t not in terms:terms.append(t)
    def count(words,term):return sum(tuple(words[i:i+len(term)])==term for i in range(len(words)-len(term)+1))
    reports=[]
    for i,s in enumerate(segments):
        if not isinstance(s,dict) or set(s)!={"expected","recognized"}:raise ValueError("invalid segment")
        r=assess(s["expected"],s["recognized"]);a,b=tokens(s["expected"]),tokens(s["recognized"])
        changes=[]
        for term in terms:
            x,y=count(a,term),count(b,term)
            if x!=y:changes.append({"term":" ".join(term),"expected_count":x,"recognized_count":y})
        reports.append({"segment":i,**r,"custom_term_changes":changes})
    return {"segments":reports,"flagged_segments":[r["segment"] for r in reports if r["state"]=="requires_pronunciation_review" or r["custom_term_changes"]],"approved":False}
