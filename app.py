import flask
from flask import Flask,render_template,request,redirect,session,Response,url_for,flash
from flask_mysqldb import MySQL
import cv2
import random
import threading
import face_recognition as fr
from datetime import date,datetime,time
import time
import os
from playsound import playsound
import winsound
from werkzeug.utils import secure_filename
app=Flask(__name__)
app.jinja_env.globals.update(VideoCapture=cv2.VideoCapture(0))
@app.context_processor#importing packages to be used in jinja template

def add_imports():
    return dict(time=time)
app.config['MYSQL_HOST']='localhost'
app.config['MYSQL_USER']='root'
app.config['MYSQL_PASSWORD']=''
app.config['MYSQL_DB']='examguru'
mysql=MySQL(app)
examrunning=False
location_changed=0
def checkstudent():
    break_outer=False
    camera = cv2.VideoCapture(0)
    frame2=None
    global location_changed
    global examrunning
    while(True):
       return_value1, frame1 = camera.read()#capturimg photo from webcam using opencv
       frame1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)#converting to grey scale
       frame1 = cv2.GaussianBlur(frame1,(25,25),0)#Noise Reduction
       if frame2 is None:
           frame2=frame1
           continue
       framediff=cv2.absdiff(frame2,frame1)
       threshold=cv2.threshold(framediff,50,255,cv2.THRESH_BINARY)[1]
       (contours,_)=cv2.findContours(threshold,cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
       if(len(contours)!=0):
           for c in contours:
               if cv2.contourArea(c) > 10000:
                   location_changed=location_changed+1
                   playsound(r'C:\Users\DA\AppData\Local\Programs\Python\Python39\examguru\voice\voicealert.wav')
                   contours=[] #alerting to stay still
       if(examrunning==False):
           break_outer=True

       if(break_outer):
           break
       if(len(contours)==0):
           continue
           
       
        

bgthread=threading.Thread(target=checkstudent)

@app.route('/examguru/login')
def myfun():
    return(render_template('login.html'))
@app.route('/examguru/index',methods=['GET','POST'])
def indexfun():
    eid=request.form['eid']
    epass=request.form['epass']
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM LOGIN")
    mysql.connection.commit()
    res=cur.fetchall()
    flag=False
    for row in res:
        if (eid==row[0] and epass==row[1]):
            usertype=row[2]
            flag=True
            break;
    if(flag):
        if(usertype==0):
         session['sid']=eid
         return(render_template('captureimage.html'))
        elif(usertype==1):
            session['fid']=eid
            cur=mysql.connection.cursor()
            cur.execute("SELECT * FROM FACULTY INNER JOIN COURSE ON FACULTY.CID=COURSE.CID WHERE FACULTY.FID=%s",(session['fid'],))
            res=cur.fetchall()
            mysql.connection.commit()      
            return(render_template('findex.html',courses=res))
        else:
            return(render_template('adminindex.html'))#index page of admin
    else:
        #write code for unauthorized access
        return(render_template('login.html'))
@app.route('/examguru/exams')
def exams():
    cid=request.args.get('cid')
    session['cid']=cid
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM EXAM WHERE CID=%s",(cid,))
    elist=cur.fetchall()
    mysql.connection.commit()
    return(render_template('exams.html',elist=elist))
@app.route('/examguru/fexam')
def fexam():
    num=0
    frame2=None
    camera = cv2.VideoCapture(0)
    location_changed=0
    while(True):
       return_value1, frame1 = camera.read()#capturimg photo from webcam using opencv
       frame1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)#converting to grey scale
       frame1 = cv2.GaussianBlur(frame1,(25,25),0)#Noise Reduction
       if frame2 is None:
           frame2=frame1
           continue
       
       framediff=cv2.absdiff(frame2,frame1)
       threshold=cv2.threshold(framediff,50,255,cv2.THRESH_BINARY)[1]
       (contours,_)=cv2.findContours(threshold,cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
       if(len(contours)!=0):
           for c in contours:
               if cv2.contourArea(c) > 5000:
                   location_changed=location_changed+1
                   playsound(r'C:\Users\DA\AppData\Local\Programs\Python\Python39\examguru\voice\voicealert.wav')
                   contours=[]
                  #alertin to stay still
                   
                   if(location_changed>3):
                       return(render_template('sindex.html'))
                   break
           if(len(contours)==0):
                continue
                    
       time.sleep(1)
       num=num+1
       if(num==200):
           break
    return(render_template('maintemplate.html'))

@app.route('/examguru/takephoto')
def takephoto():
    camera = cv2.VideoCapture(0)
    return_value, image = camera.read()#capturimg photo from webcam using opencv
    del(camera)
    filepath=r'C:\Users\DA\AppData\Local\Programs\Python\Python39\examguru\static\studentimages'#path where image has to be stored
    currentdir=os.getcwd()
    os.chdir(filepath)
    filename=session['sid']+".JPG"
    imgpath=os.path.join("studentimages/",filename)
    cv2.imwrite(filename, image)
    os.chdir(currentdir)
    return(render_template('showimage.html',imgpath=imgpath))
            
@app.route('/examguru/shome')
def shome():
    cur=mysql.connection.cursor()
    cur.execute("SELECT SPHOTO FROM STUDENT WHERE SID='"+session['sid']+"'")
    mysql.connection.commit
    photolist=cur.fetchall()
    storedphoto=photolist[0]#storedphoto
    filepath=r'C:\Users\DA\AppData\Local\Programs\Python\Python39\examguru\static\studentimages'#path where captured image is stored
    currentdir=os.getcwd()
    os.chdir(filepath)
    filename=session['sid']+".JPG"
    storedfilename="stored"+session['sid']+".JPG"
    imgpath=os.path.join(r"C:\Users\DA\AppData\Local\Programs\Python\Python39\examguru\static\studentimages",filename)
    os.chdir(currentdir)
    capturedphoto=fr.load_image_file(r"C:\Users\DA\AppData\Local\Programs\Python\Python39\examguru\static\studentimages\19UBC129.JPG")#capturedphoto
    storedphotopath=os.path.join(r"C:\Users\DA\AppData\Local\Programs\Python\Python39\examguru\static\images",storedfilename)
    storedphoto=fr.load_image_file(storedphotopath)                             
    encoding1=fr.face_encodings(storedphoto)[0]
    encoding2=fr.face_encodings(capturedphoto)[0]
    res=fr.compare_faces([encoding1],encoding2)
    if(res[0]==True):
        cur=mysql.connection.cursor()
        cur.execute("SELECT * FROM COURSE")
        mysql.connection.commit
        courses=cur.fetchall()
        return(render_template('sindex.html',courses=courses))
    else:
        return(render_template('login.html'))
@app.route('/examguru/findex')
def findex():
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM FACULTY INNER JOIN COURSE ON FACULTY.CID=COURSE.CID WHERE FACULTY.FID=%s",(session['fid'],))
    res=cur.fetchall()
    mysql.connection.commit()      
    return(render_template('findex.html',courses=res))
@app.route('/examguru/updatefpasswd',methods=['GET','POST'])
def updatefpasswd():
    updated=False
    if flask.request.method == 'POST':
        curpass=request.form['curpass']
        newpass=request.form['newpass']
        cur=mysql.connection.cursor()
        cur.execute("SELECT * FROM LOGIN WHERE USER_TYPE=1 AND PASS=%s",(curpass,))
        res=cur.fetchall()
        if(len(res)==0):
            return(render_template('messtemplate.html',mess="Unable to update your password",u1='updatefpasswd'))
        else:
            cur.execute("UPDATE LOGIN SET PASS='"+newpass+"' WHERE USER_TYPE=1 and ID='"+session['fid']+"'")
            mysql.connection.commit()
            return(render_template('updatefpasswd.html',updated=True))
    return(render_template('updatefpasswd.html'))
@app.route('/examguru/newexam')#creating new exam
def newexam():
    return render_template('newexam.html')
@app.route('/examguru/scheduleexam',methods=['GET', 'POST'])#scheduling new exam
def scheduleexam():
    cur=mysql.connection.cursor()
    examname=request.form['ename']
    examdate=request.form['yy']+":"+request.form['mm']+":"+request.form['dd']
    examstarttime=request.form['stime']
    examendtime=request.form['etime']
    examdur=request.form['dur']
    cur.execute("INSERT INTO EXAM(EXAMNAME,CID,EXAMDATE,EXAMSTARTTIME,EXAMCLOSETIME,DURATION) VALUES(%s,%s,%s,%s,%s,%s)",(examname,session['cid'],examdate,examstarttime,examendtime,examdur))
    mysql.connection.commit()
    q="SELECT * FROM EXAM WHERE CID="+session['cid']+" AND EXAMNAME='"+examname+"'"
    cur.execute(q)
    res=cur.fetchall()
    examid=res[0][0]
    session['examid']=examid
    return(redirect(url_for('addquestion')))
@app.route('/examguru/addquestion',methods=['GET','POST'])
def addquestion():
    cur=mysql.connection.cursor()
    if request.method == 'POST':
        if 'Add' in request.form:
            examid=session['examid']
            q=request.form['q']
            op1=request.form['op1']
            op2=request.form['op2']
            op3=request.form['op3']
            op4=request.form['op4']
            cur.execute("INSERT INTO QUESTIONS(QUESTION,OP1,OP2,OP3,OP4,EXAMID) VALUES (%s,%s,%s,%s,%s,%s)",(q,op1,op2,op3,op4,examid))
            mysql.connection.commit()
        else:
            return(redirect(url_for('findex')))
    cur.execute("SELECT * FROM QUESTIONS WHERE EXAMID=%s",(session['examid'],))
    qlist=cur.fetchall()
    return(render_template('addquestion.html',qlist=qlist))
        
@app.route('/examguru/courseexam')
def courseexam():
    cid=request.args.get('courseid',None)
    session['cid']=cid
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM EXAM WHERE CID='"+cid+"' ORDER BY EXAMDATE DESC")
    mysql.connection.commit()
    exams=cur.fetchall()
    session['examid']=exams[0][0]
    os.chdir(r"C:\Users\DA\AppData\Local\Programs\Python\Python39\examguru\static\examframes")#jjhkj
    return(render_template('courseexam.html',cid=cid,exams=exams))
@app.route('/examguru/selectedexam')
def selectedexam():
    examid=request.args.get('examid',None)
    examdate=request.args.get('examdate',None)
    examdate=datetime.strptime(examdate, '%Y-%m-%d').date() #We can convert a string to datetime using strptime() and datetime to date using date() function.
    #We can convert a string to datetime using strptime() function. 
    examstarttime=request.args.get('examstarttime',None)
    examstarttime=datetime.strptime(examstarttime, '%H:%M:%S').time()#examstarttime is string .....so converting it to datetime object and then to time value
    examendtime=request.args.get('examendtime',None)
    examendtime=datetime.strptime(examendtime, '%H:%M:%S').time()#examendtime is string .....so converting it to datetime object and then to time object
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM RESULT WHERE EXAMID=%s AND SID=%s",(examid,session['sid'],))
    mysql.connection.commit()
    r=cur.fetchall()
    if(len(r)!=0):
        return(redirect(url_for('examresult',examid=examid)))
    elif(examdate==date.today() and datetime.now().time()>examstarttime and datetime.now().time()<examendtime):
        cur=mysql.connection.cursor()
        cur.execute("SELECT * FROM QUESTIONS WHERE EXAMID=%s",(examid,))#taking questions randomly
        mysql.connection.commit()
        questionlist=cur.fetchall()
        session['unsortedquestionlist']=questionlist
        reslist=[]
        for q in questionlist:
            rowlist=list(q)
            newrowlist=[]
            newrowlist.append(rowlist[0])
            newrowlist.append(rowlist[1])
            temp=[]
            for j in range(2,6):
                temp.append(rowlist[j])
            random.shuffle(temp)
            newrowlist=newrowlist+temp
            reslist.append(newrowlist)
        session['questions']=reslist
        return(redirect(url_for('startexam')))
    elif(examdate==date.today()):
        return(render_template('timerexam.html',e=examstarttime))
    elif(examdate>date.today()):
        return(render_template('alertmessage.html'))
    else:
        return(render_template('maintemplate.html',r=r,today1=examdate,today2=date.today(),time1=examstarttime,time2=datetime.now().time()))


@app.route('/examguru/startexam')
def startexam():
    qlist=session['questions']
    global examrunning
    examrunning=True
    bgthread.start()
    return(render_template('startexam.html',questions=qlist))
@app.route('/examguru/viewexam')
def viewexam():
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM EXAM WHERE CID="+session['cid'])
    res=cur.fetchall()
    mysql.connection.commit()
    return(render_template('fexams.html',elist=res))
@app.route('/examguru/examend',methods=['GET','POST'])
def examend():
    global examrunning
    examrunning=False #ending camera monitoring thread
    for q in  session['unsortedquestionlist']:
        mark=0
        sans=[]
        cans=[]
        qid=str(q[0])
        enteredans=request.form[qid]
        correctans=q[2]
        if(enteredans==correctans):
            mark=mark+1
        sans.append(enteredans)
        cans.append(correctans)
    #cur=mysql.connection.cursor()
    #cur.execute("INSERT INTO RESULT(SID,EXAMID,SCORE)VALUES(%s,%s,%s)",(session['sid'],session['examid'],mark))
    #mysql.connection.commit()
    return(render_template('examend.html',mark=mark,sans=sans,cans=cans,q=session['questions']))
@app.route('/examguru/stindex')
def stindex():
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM COURSE")
    mysql.connection.commit
    courses=cur.fetchall()
    return(render_template('sindex.html',courses=courses))
@app.route('/examguru/examresult')
def examresult():
    examid=request.args['examid']
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM RESULT WHERE SID=%s AND EXAMID=%s",(session['sid'],examid,))
    mysql.connection.commit
    resultlist=cur.fetchall()
    mark=resultlist[0][3]
    return(render_template('examresult.html',mark=mark))#shows student result
@app.route('/examguru/studentresult')
def studentresult():
    examid=request.args.get('examid')
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM STUDENT INNER JOIN RESULT ON STUDENT.SID= RESULT.SID WHERE  EXAMID=%s ORDER BY RESULT.SCORE",(examid,))
    mysql.connection.commit
    resultlist=cur.fetchall()
    if(len(resultlist)==0):
        return(redirect(url_for('editexam',examid=examid)))
    else:
        return(render_template('studentresult.html',res=resultlist))#shows student result
@app.route('/examguru/studentanalysis')
def studentanalysis():
    examid=request.args.get('examid')
    session['examid']=examid
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM RESULT WHERE EXAMID IN(SELECT EXAMID FROM EXAM WHERE CID="+session['cid']+")")
    mysql.connection.commit()
    resdata=cur.fetchall()
    studentmarkdict={}
    cur.execute("SELECT * FROM STUDENT");
    studentlist=cur.fetchall()
    for s in studentlist:
        studentroll=s[0]
        q="SELECT student.SID,student.SNAME,SUM(SCORE) FROM student JOIN result ON result.SID=student.SID WHERE EXAMID IN(SELECT EXAMID FROM EXAM WHERE CID="+session['cid']+") GROUP BY RESULT.SID ORDER BY SUM(SCORE) DESC"
        cur.execute(q)
        marklist=cur.fetchall()
    return(render_template('studentanalysis.html',marklist=marklist,q=q))
@app.route('/examguru/editexam')
def editexam():
    examid=request.args.get('examid')
    session['examid']=examid
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM EXAM WHERE EXAMID=%s",(examid,))
    mysql.connection.commit()
    examdet=cur.fetchall()
    return(render_template('editexam.html',examdet=examdet))
@app.route('/examguru/updateexam',methods=['GET','POST'])
def updateexam():
    ename=request.form['ename']
    edate=request.form['yy']+":"+request.form['mm']+":"+request.form['dd']
    estart=request.form['stime']
    eend=request.form['etime']
    edur=request.form['dur']
    cur=mysql.connection.cursor()
    cur.execute("UPDATE EXAM SET EXAMNAME='"+ename+"',EXAMDATE='"+edate+"',EXAMSTARTTIME='"+estart+"',EXAMENDTIME='"+eend+"',DURATION="+edur+" WHERE EXAMID="+session['examid'])
    mysql.connection.commit()
    return(redirect(url_for('editexam',examid=session['examid'])))
@app.route('/examguru/adminindex')
def adminindex():
    return(render_template('adminindex.html'))
@app.route('/examguru/addstudent')
def addstudent():
    return(render_template('addstudent.html'))
@app.route('/examguru/insertstudentdata',methods=['GET', 'POST'])
def insertstudentdata():
    sid=request.form['sid']
    sname=request.form['sname']
    spass=request.form['spass']
    cur=mysql.connection.cursor()
    cur.execute("INSERT INTO LOGIN VALUES(%s,%s,%s)",(sid,spass,0))
    cur.execute("INSERT INTO STUDENT(SID,SNAME)VALUES(%s,%s)",(sid,sname))
    mysql.connection.commit()
    sphoto=request.files['sphoto']
    path = "C:\\Users\\DA\\AppData\\Local\\Programs\\Python\\Python39\\examguru\\static\\studentimages"
    filename = secure_filename(sid+".JPG")
    sphoto.save(os.path.join(path, filename))
    return(redirect(url_for('studentlist')))
@app.route('/examguru/studentlist')
def studentlist():
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM STUDENT")
    res=cur.fetchall()
    mysql.connection.commit()
    return(render_template('studentlist.html',slist=res))
@app.route('/examguru/removestudent')
def removestudent():
    return(redirect(url_for('studentlist')))
@app.route('/examguru/deletestudent')
def deletestudent():
    sid=request.args.get('sid')
    cur=mysql.connection.cursor()
    cur.execute("DELETE FROM LOGIN WHERE ID='"+sid+"'")
    cur.execute("DELETE FROM STUDENT WHERE SID='"+sid+"'")
    os.remove(os.path.join("C:\\Users\\DA\\AppData\\Local\\Programs\\Python\\Python39\\examguru\\static\\studentimages",sid+".JPG"))
    mysql.connection.commit()
    return(redirect(url_for('studentlist')))
@app.route('/examguru/addcourse')
def addfaculty():
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM FACULTY")
    res=cur.fetchall()
    mysql.connection.commit()
    return(render_template('addcourse.html',res=res))
@app.route('/examguru/insertcoursedata',methods=['GET','POST'])
def insertcoursedata():
    cname=request.form['cname']
    fid=request.form['fid']
    cur=mysql.connection.cursor()
    cur.execute("INSERT INTO COURSE (CNAME) VALUES('"+cname+"')")
    cur.execute("SELECT * FROM COURSE WHERE CNAME='"+cname+"'")
    r=cur.fetchall()
    rowid=r[0][0]
    cur.execute("SELECT * FROM FACULTY WHERE FID='"+fid+"'")
    r2=cur.fetchall()
    fname=r2[0][1]
    cur.execute("INSERT INTO FACULTY VALUES(%s,%s,%s)",(fid,fname,int(rowid)))
    mysql.connection.commit()
    return(redirect(url_for('courselist')))
@app.route('/examguru/courselist')
def courselist():
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM COURSE")
    res=cur.fetchall()
    mysql.connection.commit()
    return(render_template('courses.html',res=res))
@app.route('/examguru/removefaculty')
def removefaculty():
    return(render_template('maintemplate.html'))
@app.route('/examguru/addcourse')
def addcourse():
    return(render_template('maintemplate.html'))
@app.route('/examguru/removecourse')
def removecourse():
    return(redirect(url_for('courselist')))
@app.route('/examguru/deletecourse')
def deletecourse():
    cid=request.args.get('cid')
    cur=mysql.connection.cursor()
    cur.execute("DELETE FROM FACULTY WHERE CID=%s",(cid,))
    cur.execute("DELETE FROM COURSE WHERE CID=%s",(cid,))
    mysql.connection.commit()
    return(redirect(url_for('courselist')))
@app.route('/examguru/apassupdate')
def apassupdate():
    return(render_template('passwordupdate.html'))
@app.route('/examguru/updateadminpass',methods=['GET','POST'])
def updateadminpass():
    curpass=request.form['curpass']
    newpass=request.form['newpass']
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM LOGIN WHERE USER_TYPE=2 AND PASS=%s",(curpass,))
    res=cur.fetchall()
    if(len(res)==0):
        return(render_template('messtemplate.html',mess="Unable to update your password",u1='adminindex'))
    else:
        cur.execute("UPDATE LOGIN SET PASS='"+newpass+"' WHERE USER_TYPE=2")
        mysql.connection.commit()
        return(redirect(url_for('adminindex')))
    
@app.route('/examguru/maintemplate')
def maintemplatefun():
    return(render_template('maintemplate.html'))
if(__name__=='__main__'):
    app.secret_key = 'super secret key'
    app.run(debug=True)
    app.jinja_env.globals.update(VideoCapture=cv.VideoCapture)
