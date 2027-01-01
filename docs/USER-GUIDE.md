# IRIS ko Windows par kaise try karein

## Pehli baar

1. GitHub mein `iris/development` branch select karo. **Code → Download ZIP** se file lo aur poora folder extract karo.
2. Python 3.10 ya newer chahiye. Extracted folder ke andar **Start-IRIS.cmd** double-click karo. Terminal khula rakho.
3. Agar browser khud nahi khulta, terminal mein dikhaya hua `127.0.0.1` address usi laptop ke browser mein kholo. IRIS ka local server phone se directly accessible nahi hai.

## Do minute ka demo

- **Code review** mein parking example dikhega. **Line 7** par `return free or None` hai. Full parking ke case mein zero ka matlab hai saari spaces occupied hain. Unknown availability alag result hai.
- **Review & save** dabao. Finding se **Add task** karo. **Feedback** mein “Zero spaces ko zero hi dikhana hai” likhkar save karo.
- **Tasks** mein task complete karo. **History → Open** se review dobara dekho.
- Terminal mein Ctrl+C se app band karo. Dobara start karke wahi project kholo. Review, feedback aur task saved hone chahiye.

## Database kahan hai?

Windows Explorer ke address bar mein `%LOCALAPPDATA%\IRIS` likho. Default file `iris.db` hai. Agar tumne alag data folder diya hai, terminal mein exact path dekho. Repo mein [SQL schema](../database/migrations/001_initial.sql) milega. Private database kabhi GitHub par upload mat karo.

## AI aur feedback

**Model settings** mein local model choose karne par chat use kar sakte ho. Model installed nahi hai toh bhi review aur tasks kaam karte hain. App mein save kiya feedback local rehta hai. Codex ko software bug fix karwana ho toh isi development chat mein steps, expected result aur actual result bhejo. Password, API key ya private email share mat karo.
