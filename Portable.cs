using System;
using System.IO;
using System.IO.Compression;
using System.Diagnostics;
using System.Linq;
using System.Reflection;
using System.Security.Cryptography;
using System.Windows.Forms;
using System.Drawing;
using System.Collections.Generic;
class Installer {
 const string game="重生2我独自逆袭";
 static string Hash(string p) {
  using(var f=File.OpenRead(p))using(var h=SHA256.Create())return BitConverter.ToString(h.ComputeHash(f)).Replace("-","").ToLowerInvariant();
 }
 static void Check(){
  if(Process.GetProcessesByName(game).Length>0)throw new Exception("Hãy lưu và thoát game trước khi tiếp tục.");
 }
 static void Verify(string p,string hash){if(Hash(p)!=hash)throw new Exception("Tệp không khớp. Dừng cài đặt.\n"+p);}
 static void Extract(ZipArchive zip,string key,string src,string dst){
  using(var st=zip.GetEntry(key).Open()){
   if(src.EndsWith(".assets")){
    File.Copy(src,dst);
    using(var wr=File.OpenWrite(dst))using(var rd=new BinaryReader(st)){
     while(true){
      int pos;
      try{pos=rd.ReadInt32();}catch(EndOfStreamException){break;}
      int n=rd.ReadInt32();wr.Position=pos;wr.Write(rd.ReadBytes(n),0,n);
     }
    }
   }else using(var wr=File.Open(dst,FileMode.CreateNew))st.CopyTo(wr);
  }
 }
 public static string Run(string dir,int mode){
  Check();
  if(!File.Exists(Path.Combine(dir,game+".exe")))throw new Exception("Chọn thư mục chứa "+game+".exe");
  string data=Path.Combine(dir,game+"_Data"),aa=Path.Combine(data,"StreamingAssets","aa");
  string back=Path.Combine(dir,"RE2-Backup-VietHoa"),record=Path.Combine(back,"initial.txt");
  using(var zip=new ZipArchive(Assembly.GetExecutingAssembly().GetManifestResourceStream("pack"))){
   string[][] rows;
   using(var r=new StreamReader(zip.GetEntry("files").Open()))rows=r.ReadToEnd().Split('\n').Select(x=>x.Split('|')).ToArray();
   string[] paths=rows.Select(x=>Path.Combine(x[0].EndsWith(".assets")?data:x[0].EndsWith(".bundle")?Path.Combine(aa,"StandaloneWindows64"):aa,x[0])).ToArray();
   var now=paths.Select(Hash).ToArray();
   int count=paths.Length;
   for(int i=0;i<count;i++)if(!rows[i].Skip(1).Contains(now[i]))throw new Exception("Bản game khác hoặc đã có mod khác. Tệp không khớp:\n"+paths[i]);
   if(!File.Exists(record)){
    if(mode==0)throw new Exception("Chưa có bản sao lưu của bộ cài này.");
    if(!Enumerable.Range(1,5).Any(j=>rows.Select(x=>x[j]).SequenceEqual(now)))throw new Exception("Các tệp thuộc nhiều phiên bản khác nhau.");
    Directory.CreateDirectory(back);
    for(int i=0;i<count;i++){
     string b=Path.Combine(back,now[i]);
     if(!File.Exists(b)){
      string t=b+Guid.NewGuid().ToString("N");
      try{File.Copy(paths[i],t);Verify(t,now[i]);File.Move(t,b);}finally{if(File.Exists(t))File.Delete(t);}
     }
     Verify(b,now[i]);
    }
    string tmp=record+Guid.NewGuid().ToString("N");File.WriteAllLines(tmp,now);File.Move(tmp,record);
   }
   string[] initial=File.ReadAllLines(record);
   if(!Enumerable.Range(1,5).Any(j=>rows.Select(x=>x[j]).SequenceEqual(initial)))throw new Exception("Bản sao lưu không hợp lệ.");
   foreach(string h in initial)Verify(Path.Combine(back,h),h);
   var target=mode==0?initial:rows.Select(x=>x[mode]).ToArray();
   var change=Enumerable.Range(0,count).Where(i=>now[i]!=target[i]).ToList();
   if(change.Count==0)return "Game đã ở trạng thái bạn chọn.";
   string id="."+Guid.NewGuid().ToString("N");
   var done=new Stack<int>();bool clean=false;
   try{
    foreach(int i in change){
     string t=paths[i]+id;
     if(mode==0)File.Copy(Path.Combine(back,target[i]),t);
     else Extract(zip,target[i],paths[i],t);
     Verify(t,target[i]);
    }
    Check();
    foreach(int i in change){
     string p=paths[i];Verify(p,now[i]);File.Replace(p+id,p,p+id+".old");done.Push(i);
    }
    foreach(int i in change)Verify(paths[i],target[i]);
    clean=true;
   }catch{
    while(done.Count>0){string p=paths[done.Pop()];File.Replace(p+id+".old",p,null);}
    throw;
   }finally{
    foreach(int i in change){string t=paths[i]+id;if(File.Exists(t))File.Delete(t);if(clean && File.Exists(t+".old"))File.Delete(t+".old");}
   }
   return mode==0?"Đã khôi phục bản trước lần cài đầu tiên.":mode==5?"Đã cài V3 và bật mod Que cay +5 triệu.":"Đã cài V3. Mod tiền đang tắt.";
  }
 }
 [STAThread] public static void Main(){
  Application.EnableVisualStyles();
  var f=new Form{Text="RE2  |  Việt hóa V3",Font=new Font("Segoe UI",10),ClientSize=new Size(620,310),StartPosition=FormStartPosition.CenterScreen,FormBorderStyle=FormBorderStyle.FixedDialog,MaximizeBox=false};
  f.Controls.Add(new Label{Text="RE2   /   I Rise Alone",Font=new Font("Segoe UI",18,FontStyle.Bold),AutoSize=true,Left=20,Top=16});
  f.Controls.Add(new Label{Text="Chọn thư mục chứa "+game+".exe sau khi thoát game.",AutoSize=true,Left=22,Top=68});
  var path=new TextBox{Left=24,Top=98,Width=450};
  if(File.Exists(Path.Combine(Application.StartupPath,game+".exe")))path.Text=Application.StartupPath;
  var pick=new Button{Text="Chọn thư mục",Left=482,Top=95,Width=115,Height=32};
  pick.Click+=(s,e)=>{using(var dlg=new OpenFileDialog{Filter="RE2 |"+game+".exe",Title="Chọn tệp chạy game"})if(dlg.ShowDialog()==DialogResult.OK)path.Text=Path.GetDirectoryName(dlg.FileName);};
  var msg=new Label{Left=22,Top=226,Width=582,Height=78,Text="V3 dùng phông Roboto Condensed V2. Bộ cài tự sao lưu lần đầu.\nBật mod rồi dùng Que cay trong túi đồ để nhận 5.000.000 tiền."};
  f.Controls.AddRange(new Control[]{path,pick,msg});
  int x=24;
  foreach(int mode in new[]{4,5,0}){
   int m=mode;
   var btn=new Button{Left=x,Top=155,Width=184,Height=46,Text=m==4?"V3  ·  Tắt mod tiền":m==5?"V3  ·  Bật mod tiền":"Khôi phục ban đầu"};x+=194;
   btn.Click+=(s,e)=>{
    if(path.Text.Trim().Length==0){pick.PerformClick();if(path.Text.Trim().Length==0)return;}
    f.Enabled=false;f.UseWaitCursor=true;msg.Text="Đang kiểm tra và sao lưu. Vui lòng chờ…";f.Refresh();
    try{msg.Text=Run(path.Text.Trim().Trim('"'),m);}
    catch(Exception err){msg.Text="Chưa hoàn tất.";MessageBox.Show(err.Message,"RE2",MessageBoxButtons.OK,MessageBoxIcon.Warning);}
    finally{f.Enabled=true;f.UseWaitCursor=false;}
   };f.Controls.Add(btn);
  }
  Application.Run(f);
 }
}
