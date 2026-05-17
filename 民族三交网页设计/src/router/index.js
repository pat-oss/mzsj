import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('../views/HomePage.vue')
  },
  {
    path: '/city/:name',
    name: 'CityDetail',
    component: () => import('../views/CityDetail.vue'),
    props: true
  },
  {
    path: '/custom',
    name: 'CustomDesign',
    component: () => import('../views/CustomDesign.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
