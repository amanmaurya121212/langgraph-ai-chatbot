import { MessageSquarePlus, MessageSquare, Trash2, Github } from 'lucide-react';

export function Sidebar({ threads, activeId, onSelect, onNewChat, onDelete }) {
    return (
        <aside className="w-64 bg-[#1C1F26] border-r border-[#2E333D] flex flex-col h-full">
            <div className="p-4 border-b border-[#2E333D] flex items-center justify-between">
                <h1 className="text-xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
                    Bot UI
                </h1>
                <button className="text-gray-400 hover:text-white transition">
                    {/* Maybe settings icon or something */}
                </button>
            </div>

            <div className="p-3">
                <button
                    onClick={onNewChat}
                    className="w-full flex items-center gap-2 bg-blue-600 hover:bg-blue-700 text-white py-2 px-4 rounded-lg transition-all shadow-md active:scale-95"
                >
                    <MessageSquarePlus size={18} />
                    New Chat
                </button>
            </div>

            <div className="flex-1 overflow-y-auto px-2 space-y-1 custom-scrollbar">
                {threads.length === 0 && (
                    <div className="text-center text-gray-500 mt-10 text-sm">No chats yet</div>
                )}
                {threads.map(thread => (
                    <div
                        key={thread.thread_id}
                        onClick={() => onSelect(thread.thread_id)}
                        className={`group flex items-center justify-between p-2 rounded-lg cursor-pointer transition-colors ${activeId === thread.thread_id
                            ? 'bg-[#2E333D] text-white'
                            : 'text-gray-400 hover:bg-[#252830] hover:text-gray-200'
                            }`}
                    >
                        <div className="flex items-center gap-2 overflow-hidden">
                            <MessageSquare size={16} />
                            <span className="truncate text-sm font-medium max-w-[140px]">
                                {thread.title || "New Chat"}
                            </span>
                        </div>
                        <button
                            onClick={(e) => onDelete(thread.thread_id, e)}
                            className="opacity-0 group-hover:opacity-100 p-1 hover:bg-red-500/20 hover:text-red-400 rounded transition-all"
                        >
                            <Trash2 size={14} />
                        </button>
                    </div>
                ))}
            </div>

            <div className="p-4 border-t border-[#2E333D] text-xs text-gray-500 flex justify-between">
                <span>v1.0.0</span>
                <a href="#" className="hover:text-blue-400">Feedback</a>
            </div>
        </aside>
    );
}
