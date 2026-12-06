import smtplib
# Here are the email package modules we'll need
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

#COMMASPACE = ', '

# Create the container (outer) email message.
msg = MIMEMultipart()

#print 'open file'

#textfile = 'TestEmail.txt'
#fp = open(textfile, 'rb')
#msg = MIMEText(fp.read())
#fp.close()

#data_uri = open('img208-for-Web.jpg', 'rb').read().encode('base64').replace('\n', '').replace('\r','')
#img_tag = '<img src="data:image/jpeg;base64,{0}">'.format(data_uri)

html = """\
<html>
  <head></head>
  <body>
    <h1>A brand new Header of my blog</h1>
    <p><i>Now with attachments.</i></p>
    <p>Hi!<br>
       How are you?<br>
    <h2>Second header, it's smaller than the first!</h2>
       Here is the <a href="https://www.python.org">link</a> you wanted.
    </p>
  </body>
</html>
""" 

#image_html_fp = open('image.html', 'w')
#image_html_fp.write(html)
#image_html_fp.close()

msg_html = MIMEText(html, 'html')
msg.attach(msg_html)

imageFile = "img208-for-Web.jpg"
fp = open(imageFile, 'rb')
img = MIMEImage(fp.read())
fp.close()
img.add_header('Content-Disposition', 'attachment', filename=imageFile)
msg.attach(img)

msg['Subject'] = 'Yes, the subject is in the title'
msg['From'] = 'pnelsonpeabody@comcast.net'
msg['To'] = 'yiji556yuje@post.wordpress.com'
#msg['To'] = 'rhmusic2@gmail.com'
#print str(msg)

print('opening SSL')
s = smtplib.SMTP('smtp.comcast.net',587)
s.set_debuglevel(True)
s.ehlo()
s.starttls()
print('logging in')
ret = s.login('pnelsonpeabody@comcast.net', 'goflpa99')
print(str(ret))
ret = s.sendmail('pnelsonpeabody@comcast.net', ['yiji556yuje@post.wordpress.com'], msg.as_string())
#ret = s.sendmail('pnelsonpeabody@comcast.net', ['rhmusic2@gmail.com'], msg.as_string())
print(str(ret))
s.quit()
