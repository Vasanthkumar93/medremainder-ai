from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import AIConversation
from .services import ask_groq


@login_required
def chat(request):
    history = AIConversation.objects.filter(user=request.user)
    if request.method == 'POST':
        text = request.POST.get('message', '').strip()
        if text:
            AIConversation.objects.create(user=request.user, role='user', message=text)
            context = [
                {'role': 'user' if item.role == 'user' else 'assistant', 'content': item.message}
                for item in AIConversation.objects.filter(user=request.user).order_by('created_at')[:20]
            ]
            reply, error = ask_groq(context)
            if reply:
                AIConversation.objects.create(user=request.user, role='assistant', message=reply)
            elif error:
                messages.error(request, error)
        return redirect('ai_assistant:chat')
    return render(request, 'ai_assistant/chat.html', {'history': history})


@login_required
def clear_chat(request):
    if request.method == 'POST':
        AIConversation.objects.filter(user=request.user).delete()
        messages.success(request, 'Conversation cleared.')
    return redirect('ai_assistant:chat')

# Create your views here.
