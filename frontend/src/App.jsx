import { useState, useEffect } from 'react';
import axios from 'axios';
import { Sidebar } from './components/Sidebar';
import { ChatWindow } from './components/ChatWindow';

const API_URL = 'http://localhost:8000';

function App() {
  const [threadId, setThreadId] = useState(null);
  const [threads, setThreads] = useState([]);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchThreads();
  }, []);

  useEffect(() => {
    if (threadId) {
      fetchHistory(threadId);
    } else {
      setMessages([]);
    }
  }, [threadId]);

  const fetchThreads = async () => {
    try {
      const res = await axios.get(`${API_URL}/threads`);
      setThreads(res.data);
    } catch (err) {
      console.error("Failed to fetch threads", err);
    }
  };

  const fetchHistory = async (id) => {
    setLoading(true);
    try {
      const res = await axios.get(`${API_URL}/history/${id}`);
      setMessages(res.data);
    } catch (err) {
      console.error("Failed to fetch history", err);
    } finally {
      setLoading(false);
    }
  };

  const createNewChat = async () => {
    try {
      const res = await axios.post(`${API_URL}/threads`);
      const newThreadId = res.data.thread_id;
      setThreadId(newThreadId);
      await fetchThreads(); // refresh list
    } catch (err) {
      console.error("Failed to create chat", err);
    }
  };

  const sendMessage = async (text) => {
    if (!text.trim()) return;

    // Optimistic update
    const newMsg = { role: 'user', content: text };
    setMessages(prev => [...prev, newMsg]);

    // If no thread selected, create one
    let currentThreadId = threadId;
    if (!currentThreadId) {
      try {
        const res = await axios.post(`${API_URL}/threads`);
        currentThreadId = res.data.thread_id;
        setThreadId(currentThreadId);
        await fetchThreads();
      } catch (err) {
        console.error("Failed to init thread", err);
        return;
      }
    }

    try {
      const res = await axios.post(`${API_URL}/chat`, {
        message: text,
        thread_id: currentThreadId
      });
      setMessages(prev => [...prev, { role: 'assistant', content: res.data.response }]);
    } catch (err) {
      console.error("Failed to send message", err);
      setMessages(prev => [...prev, { role: 'assistant', content: "Error: Could not get response." }]);
    }
  };

  const deleteThread = async (id, e) => {
    e.stopPropagation();
    if (!confirm("Are you sure you want to delete this chat?")) return;
    try {
      await axios.delete(`${API_URL}/threads/${id}`);
      if (threadId === id) {
        setThreadId(null);
        setMessages([]);
      }
      await fetchThreads();
    } catch (err) {
      console.error("Failed to delete", err);
    }
  }

  return (
    <div className="flex h-screen bg-[#0E1117] text-white font-sans">
      <Sidebar
        threads={threads}
        activeId={threadId}
        onSelect={setThreadId}
        onNewChat={createNewChat}
        onDelete={deleteThread}
      />
      <main className="flex-1 flex flex-col relative">
        <ChatWindow
          messages={messages}
          onSendMessage={sendMessage}
          loading={loading}
          activeId={threadId}
        />
      </main>
    </div>
  );
}

export default App;
