import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'
import ChatView from '../views/ChatView.vue'

const routes = [
  { path: '/', redirect: '/chat' },
  { path: '/login', name: 'login', component: LoginView },
  { path: '/chat', name: 'chat', component: ChatView },
  { path: '/chat/:conversationId', name: 'chat-conversation', component: ChatView, props: true },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
