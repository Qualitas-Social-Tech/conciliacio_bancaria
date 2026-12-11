import { createApp, reactive } from 'vue'
import App from './App.vue'
import './index.css'

import router from './router';
import resourceManager from "../../../doppio/libs/resourceManager";
import call from "../../../doppio/libs/controllers/call";
import Auth from "../../../doppio/libs/controllers/auth";

const app = createApp(App);
const auth = reactive(new Auth());

// Plugins
app.use(router);
app.use(resourceManager);

// Provide global objects
app.provide("$auth", auth);
app.provide("$call", call);

router.beforeEach(async (to, from, next) => {
	if (to.matched.some((record) => !record.meta.isLoginPage)) {
		// this route requires auth, check if logged in
		// if not, redirect to login page.
		if (!auth.isLoggedIn) {
			window.location.href = '/login?redirect-to=%2Fbank_report_dashboard#login';
		} else {
			next();
		}
	} else {
		if (auth.isLoggedIn) {
			next({ name: 'BankReconciliationApp' });
		} else {
			next();
		}
	}
});

app.mount('#app')
