// src/router.js
import { createRouter, createWebHistory } from 'vue-router';
import BankReconciliationApp from './components/BankReconciliationApp.vue';

const routes = [
  {
    path: '/',
    name: 'BankReconciliationApp',
    component: BankReconciliationApp,
  },
  {
    path: '/login',
    beforeEnter: (to, from, next) => {
      // Redirect to Frappe's login page using an absolute URL
      window.location.href = '/login?redirect-to=%2Fbank_report_dashboard#login';
    }
  },
];

const router = createRouter({
  history: createWebHistory("/bank_report_dashboard"),
  routes,
});

export default router;
