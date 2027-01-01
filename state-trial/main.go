package main
import("fmt";"os";"time";"syscall";"bytes")
func stop(s string){fmt.Println(s);os.Exit(42)}
func save(name,value string){
 f,e:=os.OpenFile("/state/"+name,os.O_CREATE|os.O_WRONLY|os.O_EXCL,0600)
 if e!=nil{stop("refused-create")}
 if _,e=f.WriteString(value);e!=nil||f.Sync()!=nil||f.Close()!=nil{stop("unknown")}
 d,e:=os.Open("/state");if e!=nil||d.Sync()!=nil{stop("unknown")};d.Close()
}
func read(n string)string{b,e:=os.ReadFile("/state/"+n);if os.IsNotExist(e){return ""};if e!=nil||len(b)==0{stop("unknown")};return string(b)}
func pause(stage string){fmt.Println(stage);for i:=1;;i++{fmt.Printf("pulse %d\n",i);time.Sleep(200*time.Millisecond)}}
func main(){
 b,e:=os.ReadFile("/token");if e!=nil||len(b)!=32||bytes.Count(b,[]byte{0})>0{stop("refused-token")}
 if read("anchor")!="fixture"{stop("refused-state")}
 lock,e:=os.Open("/state/anchor");if e!=nil||syscall.Flock(int(lock.Fd()),syscall.LOCK_EX|syscall.LOCK_NB)!=nil{stop("busy")};defer lock.Close()
 c,x,r:=read("claim"),read("effect"),read("receipt")
 if c=="op"&&x=="done"&&r=="ok"{fmt.Println("replay");return}
 if c=="op"&&x=="done"&&r==""{save("receipt","ok");fmt.Println("reconciled");return}
 if c!=""||x!=""||r!=""{stop("unknown")}
 save("claim","op");if os.Args[1]=="claim"{pause("claimed")}
 save("effect","done");if os.Args[1]=="effect"{pause("applied")}
 save("receipt","ok");fmt.Println("committed")
}
