import { Send, Bot, User, Loader2 } from 'lucide-react';
import { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

export function ChatWindow({ messages, onSendMessage, loading, activeId }) {
    const [input, setInput] = useState('');
    const bottomRef = useRef(null);

    useEffect(() => {
        bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages, loading]);

    const handleSubmit = (e) => {
        e.preventDefault();
        if (!input.trim() || loading) return;
        onSendMessage(input);
        setInput('');
    };

    if (!activeId) {
        return (
            <div className="h-full flex flex-col items-center justify-center text-center p-8">
                <div className="w-24 h-24 bg-[#1C1F26] rounded-full flex items-center justify-center mb-6 shadow-xl">
                    <Bot size={48} className="text-blue-500" />
                </div>
                <h2 className="text-3xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent mb-4">
                    Welcome to AI Chat
                </h2>
                <p className="text-gray-400 max-w-md">
                    Start a new conversation to begin. I can answer questions, help with tasks, and more.
                </p>
            </div>
        );
    }

    return (
        <div className="flex flex-col h-full bg-[#0E1117]">
            {/* Header */}
            <div className="h-16 border-b border-[#2E333D] flex items-center px-6">
                <span className="text-gray-400 text-sm">Chat ID: <span className="font-mono text-gray-500">{activeId?.slice(0, 8)}</span></span>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-6 space-y-6 custom-scrollbar">
                {messages.length === 0 && !loading && (
                    <div className="text-center text-gray-500 mt-20">Type a message to start...</div>
                )}
                <AnimatePresence initial={false}>
                    {messages.map((msg, idx) => (
                        <motion.div
                            key={idx}
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            className={`flex gap-4 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                        >
                            {msg.role === 'assistant' && (
                                <div className="w-8 h-8 rounded-full bg-blue-600 flex items-center justify-center shrink-0 mt-1">
                                    <Bot size={16} className="text-white" />
                                </div>
                            )}

                            <div className={`max-w-[70%] rounded-2xl px-5 py-3 shadow-sm ${msg.role === 'user'
                                    ? 'bg-blue-600 text-white rounded-br-none'
                                    : 'bg-[#1C1F26] text-gray-100 border border-[#2E333D] rounded-bl-none'
                                }`}>
                                <div className="leading-relaxed whitespace-pre-wrap">{msg.content}</div>
                            </div>

                            {msg.role === 'user' && (
                                <div className="w-8 h-8 rounded-full bg-[#2E333D] flex items-center justify-center shrink-0 mt-1">
                                    <User size={16} className="text-gray-400" />
                                </div>
                            )}
                        </motion.div>
                    ))}
                </AnimatePresence>

                {loading && (
                    <motion.div
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        className="flex gap-4 justify-start"
                    >
                        <div className="w-8 h-8 rounded-full bg-blue-600 flex items-center justify-center shrink-0 mt-1">
                            <Bot size={16} className="text-white" />
                        </div>
                        <div className="bg-[#1C1F26] text-gray-100 border border-[#2E333D] rounded-2xl rounded-bl-none px-5 py-3 flex items-center gap-2">
                            <Loader2 size={16} className="animate-spin text-gray-400" />
                            <span className="text-sm text-gray-400">Thinking...</span>
                        </div>
                    </motion.div>
                )}
                <div ref={bottomRef} />
            </div>

            {/* Input */}
            <div className="p-4 border-t border-[#2E333D] bg-[#0E1117]">
                <form onSubmit={handleSubmit} className="max-w-4xl mx-auto relative">
                    <input
                        type="text"
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        placeholder="Message chatbot..."
                        className="w-full bg-[#1C1F26] text-white border border-[#2E333D] rounded-xl pl-4 pr-12 py-3 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition-all placeholder-gray-500"
                    />
                    <button
                        type="submit"
                        disabled={!input.trim() || loading}
                        className="absolute right-2 top-2 p-1.5 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:hover:bg-blue-600 transition-colors"
                    >
                        <Send size={18} />
                    </button>
                </form>
                <div className="text-center mt-2">
                    <span className="text-xs text-gray-600">AI can make mistakes. Check important info.</span>
                </div>
            </div>
        </div>
    );
}
