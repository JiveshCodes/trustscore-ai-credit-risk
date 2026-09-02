import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import { MessageSquare, X, Send, Bot, User, Loader2, Image as ImageIcon, Sparkles, Download } from 'lucide-react';

const Chatbot = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    { 
      role: 'assistant', 
      content: 'Hello! I am TrustScore AI Assistant. You can ask me questions, attach screenshots/images for analysis, or ask me to generate images/diagrams!' 
    }
  ]);
  const [input, setInput] = useState('');
  const [selectedImage, setSelectedImage] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  
  const messagesEndRef = useRef(null);
  const fileInputRef = useRef(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, selectedImage]);

  const handleImageSelect = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (file.size > 5 * 1024 * 1024) {
      alert("Please select an image smaller than 5MB.");
      return;
    }

    const reader = new FileReader();
    reader.onloadend = () => {
      setSelectedImage(reader.result);
    };
    reader.readAsDataURL(file);
  };

  const removeSelectedImage = () => {
    setSelectedImage(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const handleSend = async (e) => {
    e?.preventDefault();
    if ((!input.trim() && !selectedImage) || isLoading) return;

    const userMessage = { 
      role: 'user', 
      content: input.trim() || (selectedImage ? 'Attached an image for analysis.' : ''),
      image: selectedImage 
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    const currentImage = selectedImage;
    setSelectedImage(null);
    if (fileInputRef.current) fileInputRef.current.value = '';
    setIsLoading(true);

    try {
      // Build request payload
      const requestPayload = messages.concat(userMessage).map(msg => ({
        role: msg.role,
        content: msg.content,
        image: msg.image || null
      }));

      const response = await axios.post('/api/v1/chat/message', {
        messages: requestPayload
      });
      
      setMessages((prev) => [
        ...prev, 
        { 
          role: 'assistant', 
          content: response.data.reply,
          imageUrl: response.data.image_url || null
        }
      ]);
    } catch (error) {
      console.error('Chat API Error:', error);
      setMessages((prev) => [
        ...prev, 
        { 
          role: 'assistant', 
          content: 'Sorry, I encountered an error communicating with the server. Please check your API key or image input.' 
        }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <>
      {/* Floating Toggle Button */}
      {!isOpen && (
        <button
          onClick={() => setIsOpen(true)}
          className="fixed bottom-6 right-6 p-4 rounded-full bg-gradient-to-tr from-brand-600 to-purple-600 text-white shadow-xl shadow-brand-500/30 hover:scale-110 transition-transform duration-300 z-50 flex items-center justify-center animate-bounce-slight"
          title="Open TrustScore AI Assistant"
        >
          <MessageSquare size={24} />
        </button>
      )}

      {/* Chat Window */}
      {isOpen && (
        <div className="fixed bottom-6 right-6 w-[350px] sm:w-[420px] h-[540px] max-h-[85vh] bg-slate-900/95 backdrop-blur-xl border border-brand-500/30 shadow-[0_0_50px_rgba(99,102,241,0.25)] rounded-3xl flex flex-col overflow-hidden z-50 animate-fade-in">
          
          {/* Header */}
          <div className="bg-gradient-to-r from-brand-600 via-indigo-600 to-purple-600 p-4 flex items-center justify-between shadow-md">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-xl bg-white/20">
                <Bot size={20} className="text-white" />
              </div>
              <div>
                <h3 className="text-sm font-black text-white tracking-wide flex items-center gap-1.5">
                  TrustScore AI Assistant
                  <Sparkles size={14} className="text-amber-300 animate-pulse" />
                </h3>
                <p className="text-[10px] font-bold text-white/80">Groq LLM • Vision • Image Gen</p>
              </div>
            </div>
            <button
              onClick={() => setIsOpen(false)}
              className="p-1.5 rounded-full hover:bg-white/20 text-white/80 hover:text-white transition-colors"
            >
              <X size={18} />
            </button>
          </div>

          {/* Messages Area */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4 custom-scrollbar bg-slate-950/50">
            {messages.map((msg, idx) => (
              <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className={`flex gap-3 max-w-[88%] ${msg.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}>
                  
                  {/* Avatar */}
                  <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center mt-1 ${
                    msg.role === 'user' ? 'bg-brand-500/20 text-brand-400' : 'bg-purple-500/20 text-purple-400'
                  }`}>
                    {msg.role === 'user' ? <User size={14} /> : <Bot size={14} />}
                  </div>

                  {/* Message Content Container */}
                  <div className={`p-3.5 rounded-2xl text-sm font-medium leading-relaxed ${
                    msg.role === 'user' 
                      ? 'bg-brand-600 text-white rounded-tr-sm shadow-md' 
                      : 'bg-slate-800/90 text-slate-200 rounded-tl-sm border border-slate-700/60 shadow-sm'
                  }`}>
                    {/* Uploaded image inside user bubble */}
                    {msg.image && (
                      <div className="mb-2.5 rounded-xl overflow-hidden border border-white/20">
                        <img src={msg.image} alt="User attachment" className="w-full max-h-48 object-cover" />
                      </div>
                    )}

                    {/* Text Message */}
                    <div className="whitespace-pre-wrap">{msg.content}</div>

                    {/* AI Generated Image inside assistant bubble */}
                    {msg.imageUrl && (
                      <div className="mt-3 rounded-xl overflow-hidden border border-brand-500/40 bg-slate-950 p-1 relative group">
                        <img 
                          src={msg.imageUrl} 
                          alt="AI Generated Visualization" 
                          className="w-full h-auto max-h-64 object-cover rounded-lg shadow-inner" 
                        />
                        <div className="p-2 flex items-center justify-between bg-slate-900/90 rounded-b-lg text-xs border-t border-slate-800">
                          <span className="text-slate-400 text-[11px] font-semibold">AI Generated Image</span>
                          <a 
                            href={msg.imageUrl} 
                            target="_blank" 
                            rel="noopener noreferrer" 
                            download="ai-generated-image.png" 
                            className="flex items-center gap-1 text-brand-400 hover:text-brand-300 font-bold"
                          >
                            <Download size={13} /> Save
                          </a>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}
            
            {/* Loading Indicator */}
            {isLoading && (
              <div className="flex justify-start">
                <div className="flex gap-3 max-w-[85%] flex-row">
                  <div className="flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center mt-1 bg-purple-500/20 text-purple-400">
                    <Loader2 size={14} className="animate-spin" />
                  </div>
                  <div className="p-3.5 rounded-2xl text-sm bg-slate-800 text-slate-400 rounded-tl-sm border border-slate-700/50 flex items-center gap-1.5">
                    <span className="w-1.5 h-1.5 bg-brand-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                    <span className="w-1.5 h-1.5 bg-brand-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                    <span className="w-1.5 h-1.5 bg-brand-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Image Selected Preview Banner */}
          {selectedImage && (
            <div className="px-3 py-2 bg-slate-900 border-t border-slate-800 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <img src={selectedImage} alt="Selected preview" className="w-10 h-10 object-cover rounded-lg border border-brand-500/50" />
                <span className="text-xs text-slate-300 font-medium">Image attached for analysis</span>
              </div>
              <button
                type="button"
                onClick={removeSelectedImage}
                className="p-1 rounded-full text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
              >
                <X size={16} />
              </button>
            </div>
          )}

          {/* Input Form */}
          <form onSubmit={handleSend} className="p-3 bg-slate-900 border-t border-slate-800/80">
            <input 
              type="file" 
              ref={fileInputRef} 
              accept="image/*" 
              onChange={handleImageSelect} 
              className="hidden" 
            />

            <div className="flex items-center gap-2 bg-slate-950 p-1.5 rounded-2xl border border-slate-700/50 focus-within:border-brand-500/50 transition-colors">
              {/* Image Upload Button */}
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                disabled={isLoading}
                className="p-2 rounded-xl text-slate-400 hover:text-brand-400 hover:bg-slate-900 transition-colors disabled:opacity-50 flex-shrink-0"
                title="Attach screenshot or image"
              >
                <ImageIcon size={18} />
              </button>

              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder={selectedImage ? "Ask about this image..." : "Ask query or 'generate image of...'"}
                className="flex-1 bg-transparent text-white text-sm px-1 py-1.5 outline-none placeholder:text-slate-500"
                disabled={isLoading}
              />
              
              <button
                type="submit"
                disabled={(!input.trim() && !selectedImage) || isLoading}
                className="p-2.5 rounded-xl bg-brand-600 hover:bg-brand-500 text-white disabled:opacity-50 disabled:hover:bg-brand-600 transition-colors flex-shrink-0 shadow-sm"
              >
                <Send size={16} />
              </button>
            </div>
          </form>
        </div>
      )}
    </>
  );
};

export default Chatbot;

