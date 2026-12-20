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
  if(Process.GetProcessesByName(game).Length>0)throw new Exception(T("Save and close the game first.","Hãy lưu và thoát game trước khi tiếp tục.","请先保存并退出游戏。"));
 }
 static void Verify(string p,string hash){if(Hash(p)!=hash)throw new Exception(T("File mismatch. Installation stopped.\n","Tệp không khớp. Dừng cài đặt.\n","文件不匹配，安装已停止。\n")+p);}
 static int lang=System.Globalization.CultureInfo.CurrentUICulture.TwoLetterISOLanguageName=="vi"?1:System.Globalization.CultureInfo.CurrentUICulture.TwoLetterISOLanguageName=="zh"?2:0;
 static string T(string en,string vi,string zh){return lang==1?vi:lang==2?zh:en;}
 [System.Runtime.InteropServices.DllImport("msdelta.dll",CharSet=System.Runtime.InteropServices.CharSet.Unicode,SetLastError=true,ExactSpelling=true)]
 static extern bool ApplyDeltaW(long flags,string source,string patch,string target);
 static int Count(byte[] b, ref int p,int n){
  if(n==15){int x;do{x=b[p++];n+=x;}while(x==255);}return n;
 }
 static byte[] Expand(byte[] b,int n){
  var a=new byte[n];int i=0,j=0;
  while(i<b.Length){
   int token=b[i++],len=Count(b,ref i,token>>4);
   Buffer.BlockCopy(b,i,a,j,len);i+=len;j+=len;
   if(i==b.Length)break;
   int distance=b[i]+256*b[i+1];i+=2;
   int m=Count(b,ref i,token&15)+4;
   while(m-->0){a[j]=a[j-distance];j++;}
  }
  if(j!=n)throw new InvalidDataException();return a;
 }
 static void Extract(ZipArchive zip,string key,string src,string dst){
  var entry=zip.GetEntry(key);
  if(entry==null)throw new Exception(T("Disable the money mod and use a supported build.","Hãy tắt mod tiền và dùng bản game tương thích.","请关闭金钱模组并使用兼容版本。"));
  string basis=dst+".basis",delta=dst+".diff";
  try{
   using(var rd=new BinaryReader(entry.Open())){
    int plan=rd.ReadInt32(),size=rd.ReadInt32();
    string input=src;
    if(plan>0){
     using(var reader=new BinaryReader(File.OpenRead(src)))
     using(var writer=File.Create(basis)){
      reader.BaseStream.Position=rd.ReadInt32();
      for(int i=4;i<plan;i+=8){
       int length=rd.ReadInt32(),n=rd.ReadInt32();
       byte[] b=reader.ReadBytes(length);
       if(n>0)b=Expand(b,n);
       writer.Write(b,0,b.Length);
      }
     }
     input=basis;
    }
    if(size==0){
     using(var patch=File.Create(delta))rd.BaseStream.CopyTo(patch);
     if(!ApplyDeltaW(0,input,delta,dst))throw new System.ComponentModel.Win32Exception(System.Runtime.InteropServices.Marshal.GetLastWin32Error());
    }else using(var wr=File.Create(dst)) {
     using(var f=File.OpenRead(input)){wr.Position=size-f.Length;f.CopyTo(wr);}
     while(true){
      int pos;try{pos=rd.ReadInt32();}catch(EndOfStreamException){break;}
      int n=rd.ReadInt32();wr.Position=pos;wr.Write(rd.ReadBytes(n),0,n);
     }
    }
   }
  }finally{File.Delete(basis);File.Delete(delta);}
 }
 public static string Run(string dir,int mode){
  Check();
  if(File.Exists(Path.Combine(dir,"RE2-ItemBackup","active.json")))throw new Exception(T("Disable both item mods first.","Tắt cả hai mod vật phẩm trước.","请先关闭两个道具模组。"));
  if(!File.Exists(Path.Combine(dir,game+".exe")))throw new Exception(T("Select the folder containing ","Chọn thư mục chứa ","请选择游戏目录 ")+game+".exe");
  string data=Path.Combine(dir,game+"_Data"),aa=Path.Combine(data,"StreamingAssets","aa");
  string back=Path.Combine(dir,"RE2-Backup-VietHoa"),record=Path.Combine(back,"initial.txt");
  using(var zip=new ZipArchive(Assembly.GetExecutingAssembly().GetManifestResourceStream("pack"))){
   string[][] rows;
   using(var r=new StreamReader(zip.GetEntry("files").Open()))rows=r.ReadToEnd().Split('\n').Select(x=>x.Split('|')).ToArray();
   string[] paths=rows.Select(x=>Path.Combine(x[0].EndsWith(".assets")?data:x[0].EndsWith(".bundle")?Path.Combine(aa,"StandaloneWindows64"):aa,x[0])).ToArray();
   var now=paths.Select(Hash).ToArray();
   int count=paths.Length;
   for(int i=0;i<count;i++)if(!rows[i].Skip(1).Contains(now[i]))throw new Exception(T("Unsupported or modified file. Disable mods first.\n","Bản game khác hoặc đã có mod khác. Tệp không khớp:\n","文件不匹配，请先关闭模组。\n")+paths[i]);
   if(!File.Exists(record)){
    if(mode==0)throw new Exception(T("No backup found.","Chưa có bản sao lưu của bộ cài này.","没有找到备份。"));
    if(!Enumerable.Range(1,7).Any(j=>rows.Select(x=>x[j]).SequenceEqual(now)))throw new Exception(T("Mixed game versions.","Các tệp thuộc nhiều phiên bản khác nhau.","游戏文件版本不一致。"));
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
   if(!Enumerable.Range(1,7).Any(j=>rows.Select(x=>x[j]).SequenceEqual(initial)))throw new Exception(T("Invalid backup.","Bản sao lưu không hợp lệ.","备份无效。"));
   foreach(string h in initial)Verify(Path.Combine(back,h),h);
   // Preserve the legacy fixed reward only on installs that already have it.
   if(mode==4 && new[]{6,7}.Any(j=>rows.Select(x=>x[j]).SequenceEqual(now)))mode=7;
   var target=mode==0?initial:rows.Select(x=>x[mode]).ToArray();
   var change=Enumerable.Range(0,count).Where(i=>now[i]!=target[i]).ToList();
   if(change.Count==0)return T("Already applied.","Game đã ở trạng thái bạn chọn.","已是所选状态。");
   string id="."+Guid.NewGuid().ToString("N").Substring(0,12);
   var done=new Stack<int>();bool clean=false;
   try{
    foreach(int i in change){
     string t=paths[i]+id;
     if(mode==0)File.Copy(Path.Combine(back,target[i]),t);
     else Extract(zip,now[i]+target[i],paths[i],t);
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
   return mode==0?T("Restored initial files.","Đã khôi phục bản ban đầu.","初始文件已还原。"):T("Vietnamese V3 installed.","Đã cài Việt hóa V3.","越南语补丁 V3 安装成功。");
  }
 }
 [STAThread] public static void Main(){
  Application.EnableVisualStyles();
  var f=new Form{Font=new Font("Segoe UI",10),ClientSize=new Size(620,305),StartPosition=FormStartPosition.CenterScreen,FormBorderStyle=FormBorderStyle.FixedDialog,MaximizeBox=false};
  var language=new ComboBox{Left=453,Top=21,Width=142,DropDownStyle=ComboBoxStyle.DropDownList};
  language.Items.AddRange(new string[]{"English","Tiếng Việt","简体中文"});
  f.Controls.Add(new Label{Text="RE2   /   I Rise Alone",Font=new Font("Segoe UI",18,FontStyle.Bold),AutoSize=true,Left=20,Top=16});
  var hint=new Label{AutoSize=true,Left=22,Top=68};
  var path=new TextBox{Left=24,Top=98,Width=450};
  if(File.Exists(Path.Combine(Application.StartupPath,game+".exe")))path.Text=Application.StartupPath;
  var pick=new Button{Left=482,Top=95,Width=115,Height=32};
  pick.Click+=(s,e)=>{using(var dlg=new OpenFileDialog{Filter="RE2 |"+game+".exe",Title=T("Select game executable","Chọn tệp chạy game","选择游戏程序")})if(dlg.ShowDialog()==DialogResult.OK)path.Text=Path.GetDirectoryName(dlg.FileName);};
  var msg=new Label{Left=22,Top=218,Width=582,Height=82};
  var install=new Button{Left=24,Top=151,Width=277,Height=46};
  var restore=new Button{Left=319,Top=151,Width=277,Height=46};
  f.Controls.AddRange(new Control[]{language,hint,path,pick,msg,install,restore});
  language.SelectedIndexChanged+=(s,e)=>{
   lang=language.SelectedIndex;
   f.Text="RE2   /   "+T("Vietnamese patch","Việt hóa","越南语补丁")+"   v1.0.0";
   hint.Text=T("Exit the game and locate ","Thoát game rồi chọn ","退出游戏后选择 ")+game+".exe";
   pick.Text=T("Browse","Chọn thư mục","浏览");
   install.Text=T("Install Vietnamese V3","Cài Việt hóa V3","安装越南语补丁 V3");
   restore.Text=T("Restore initial files","Khôi phục ban đầu","还原初始文件");
   msg.Text=T("The installer backs up your files. Disable any money mod in the trainer first.","Bộ cài tự sao lưu tệp. Hãy tắt mod tiền trong trainer trước khi đổi bản dịch.","安装前会自动备份。请先在修改器里关闭金钱模组。");
  };
  language.SelectedIndex=lang;
  foreach(var btn in new[]{install,restore}){
   int m=btn==install?4:0;
   btn.Click+=(s,e)=>{
    if(path.Text.Trim().Length==0){pick.PerformClick();if(path.Text.Trim().Length==0)return;}
    f.Enabled=false;f.UseWaitCursor=true;msg.Text=T("Checking files…","Đang kiểm tra tệp…","正在校验文件…");f.Refresh();
    try{msg.Text=Run(path.Text.Trim().Trim('"'),m);}
    catch(Exception err){msg.Text=T("Could not finish.","Chưa hoàn tất.","操作未完成。");MessageBox.Show(err.Message,"RE2",MessageBoxButtons.OK,MessageBoxIcon.Warning);}
    finally{f.Enabled=true;f.UseWaitCursor=false;}
   };
  }
  Application.Run(f);
 }
}
