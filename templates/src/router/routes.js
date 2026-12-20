const routes = [{
  path: '/',
  component: () => import('layouts/MainLayout.vue'),
  children: [
    {
      path: '',
      name: 'web_index',
      redirect: { name: 'stocklist' }
    },
    {
      path: 'stock',
      name: 'stock',
      component: () => import('pages/labborrow/inventory-layout.vue'),
      redirect: { name: 'stocklist' },
      children: [
        {
          path: 'stocklist',
          name: 'stocklist',
          component: () => import('pages/labborrow/inventory.vue')
        },
        {
          path: 'batchinbound',
          name: 'stockbatchinbound',
          component: () => import('pages/labborrow/inbound.vue')
        }
      ]
    },
    {
      path: 'labborrow',
      name: 'labborrow',
      component: () => import('pages/labborrow/labborrow.vue'),
      redirect: { name: 'labmyborrow' },
      children: [
        {
          path: 'myborrow',
          name: 'labmyborrow',
          component: () => import('pages/labborrow/myborrow.vue')
        },
        {
          path: 'details',
          name: 'labborrowdetail',
          component: () => import('pages/labborrow/myborrow.vue')
        },
        {
          path: 'approve',
          name: 'labapprove',
          component: () => import('pages/labborrow/approve.vue')
        }
      ]
    },
    {
      path: 'staff',
      name: 'staff',
      component: () => import('pages/staff/staff.vue'),
      redirect: { name: 'stafflist' },
      children: [
        {
          path: 'stafflist',
          name: 'stafflist',
          component: () => import('pages/staff/stafflist.vue')
        }
      ]
    },
    {
      path: 'registerapprove',
      name: 'registerapprove',
      component: () => import('pages/staff/registerapprove.vue')
    },
    {
      path: 'oplog',
      name: 'oplog',
      component: () => import('pages/staff/oplog.vue')
    },
    {
      path: 'todo',
      name: 'todo',
      component: () => import('pages/staff/todo.vue')
    },
    {
      path: 'suggestion',
      name: 'suggestion',
      component: () => import('pages/staff/suggestion.vue')
    },
    {
      path: 'productdemands',
      name: 'productdemands',
      component: () => import('pages/staff/productdemands.vue')
    },
    {
      path: 'usercenter',
      name: 'usercenter',
      component: () => import('pages/staff/usercenter.vue')
    },
    {
      path: 'emailsystem',
      name: 'emailsystem',
      component: () => import('pages/staff/emailsystem.vue')
    },
    {
      path: 'about',
      name: 'about',
      component: () => import('pages/about.vue')
    },
    {
      path: 'userguide',
      name: 'userguide',
      component: () => import('pages/staff/userguide.vue')
    }
  ]
}]

if (process.env.MODE !== 'ssr') {
  routes.push({
    path: '*',
    component: () => import('pages/Error404.vue')
  })
}

export default routes
