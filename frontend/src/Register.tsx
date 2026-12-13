import { useState } from "react";
import { register, login } from "./api";
import { useNavigate } from "react-router-dom";

export default function Register() {
  const [loginVal, setLoginVal] = useState("");
  const [password, setPassword] = useState("");
  const [msg, setMsg] = useState<{ type: "ok" | "err"; text: string } | null>(null);
  const [isLoginMode, setIsLoginMode] = useState(false);
  const navigate = useNavigate();

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg(null);
    try {
      if (isLoginMode) {
        await login(loginVal, password);
        navigate("/dashboard");
      } else {
        const res = await register(loginVal, password);
        setMsg({ type: "ok", text: res.message });
        await login(loginVal, password);
        setTimeout(() => navigate("/dashboard"), 500);
      }
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      const text = Array.isArray(detail) ? detail.map((d: any) => d.msg).join("; ") : detail || "Ошибка";
      setMsg({ type: "err", text });
    }
  };

  return (
    <div style={{ maxWidth: 400, margin: "80px auto", fontFamily: "sans-serif" }}>
      <h2>{isLoginMode ? "Вход в систему" : "Регистрация"}</h2>
      <form onSubmit={submit}>
        <div style={{ marginBottom: 12 }}>
          <input placeholder="Логин" value={loginVal} onChange={e => setLoginVal(e.target.value)} style={{ width: "100%", padding: 8 }} />
        </div>
        <div style={{ marginBottom: 12 }}>
          <input type="password" placeholder="Пароль" value={password} onChange={e => setPassword(e.target.value)} style={{ width: "100%", padding: 8 }} />
        </div>
        <button type="submit" style={{ width: "100%", padding: 10, cursor: "pointer" }}>
          {isLoginMode ? "Войти" : "Зарегистрироваться"}
        </button>
      </form>
      {msg && <p style={{ color: msg.type === "ok" ? "green" : "red", marginTop: 12 }}>{msg.text}</p>}
      <p onClick={() => { setIsLoginMode(!isLoginMode); setMsg(null); }} style={{ textAlign: "center", cursor: "pointer", color: "blue", marginTop: 15 }}>
        {isLoginMode ? "Нет аккаунта? Зарегистрироваться" : "Уже есть аккаунт? Войти"}
      </p>
    </div>
  );
}