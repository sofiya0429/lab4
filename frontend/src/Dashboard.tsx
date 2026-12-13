import { useEffect, useState } from "react";
import { fetchMe, fetchPosts, editPost, deletePost } from "./api";
import { useNavigate } from "react-router-dom";

interface Me { login: string; roles: string[]; permissions: string[]; }
interface Post { id: number; title: string; content: string; }

export default function Dashboard() {
  const [me, setMe] = useState<Me | null>(null);
  const [posts, setPosts] = useState<Post[]>([]);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editTitle, setEditTitle] = useState("");
  const [editContent, setEditContent] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      setMe(await fetchMe());
      setPosts(await fetchPosts());
    } catch {
      localStorage.removeItem("token");
      navigate("/register");
    }
  };

  const handleEditClick = (post: Post) => {
    setEditingId(post.id);
    setEditTitle(post.title);
    setEditContent(post.content);
  };

  const handleSave = async (id: number) => {
    try {
      await editPost(id, editTitle, editContent);
      setEditingId(null);
      loadData();
    } catch (err: any) {
      alert(err.response?.data?.detail || "Ошибка при редактировании");
    }
  };

  const handleDelete = async (id: number) => {
    if (!window.confirm("Вы уверены, что хотите удалить этот пост?")) return;
    try {
      await deletePost(id);
      loadData();
    } catch (err: any) {
      alert(err.response?.data?.detail || "Ошибка при удалении");
    }
  };

  if (!me) return <p style={{ textAlign: "center", marginTop: 50 }}>Загрузка...</p>;

  const canEdit = me.permissions.includes("comments:moderate") || me.permissions.includes("admin:panel");
  const canDelete = me.permissions.includes("admin:panel");

  return (
    <div style={{ maxWidth: 800, margin: "40px auto", fontFamily: "sans-serif" }}>
      <h2>Панель: {me.login}</h2>
      <p><b>Роли:</b> {me.roles.join(", ")}</p>
      <p><b>Права:</b> {me.permissions.join(", ")}</p>
      
      <h3>Посты на форуме</h3>
      
      <div style={{ display: "flex", flexDirection: "column", gap: "15px" }}>
        {posts.map(post => (
          <div key={post.id} style={{ border: "1px solid #ccc", padding: "15px", borderRadius: "8px" }}>
            {editingId === post.id ? (
              <div>
                <input value={editTitle} onChange={e => setEditTitle(e.target.value)} style={{ width: "100%", padding: 8, marginBottom: 10 }} />
                <textarea value={editContent} onChange={e => setEditContent(e.target.value)} style={{ width: "100%", padding: 8, marginBottom: 10, height: 80 }} />
                <button onClick={() => handleSave(post.id)} style={{ marginRight: 10, cursor: "pointer" }}>Сохранить</button>
                <button onClick={() => setEditingId(null)} style={{ cursor: "pointer" }}>Отмена</button>
              </div>
            ) : (
              <div>
                <h4 style={{ marginTop: 0 }}>{post.title}</h4>
                <p>{post.content}</p>
                <div style={{ display: "flex", gap: 10 }}>
                  {canEdit && (
                    <button onClick={() => handleEditClick(post)} style={{ cursor: "pointer" }}>Редактировать</button>
                  )}
                  {canDelete && (
                    <button onClick={() => handleDelete(post.id)} style={{ color: "red", cursor: "pointer" }}>Удалить</button>
                  )}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>

      <button onClick={() => { localStorage.removeItem("token"); navigate("/register"); }} style={{ marginTop: 20, padding: "8px 16px", cursor: "pointer" }}>
        Выйти
      </button>
    </div>
  );
}