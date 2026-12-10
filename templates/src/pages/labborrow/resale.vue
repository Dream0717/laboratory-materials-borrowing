<template>
  <div>
    <q-table :data="rows" :columns="columns" row-key="id" flat bordered :loading="loading" hide-bottom>
      <template v-slot:top>
        <q-btn icon="refresh" label="刷新" @click="load" />
        <q-space />
        <q-btn v-if="isManager" color="deep-orange" label="管理员审批" @click="load" />
      </template>
      <template v-slot:body-cell-attachments="props">
        <q-td :props="props"><q-btn v-for="(url, i) in props.row.attachments" :key="url" dense flat color="primary" :label="'附件' + (i + 1)" @click="preview(url, props.row.attachment_names && props.row.attachment_names[i])" /></q-td>
      </template>
      <template v-slot:body-cell-action="props">
        <q-td :props="props">
            <q-btn v-if="isManager && props.row.status === 'pending'" dense color="positive" label="通过" @click="review(props.row, 'approve')" />
          <q-btn v-if="isManager && props.row.status === 'pending'" dense color="negative" label="驳回" @click="review(props.row, 'reject')" />
        </q-td>
      </template>
    </q-table>
    <q-dialog v-model="formDlg"><q-card style="min-width: 440px"><q-card-section class="text-h6">提交转销申请</q-card-section><q-card-section>
      <q-select v-model="form.borrow_id" :options="borrowOptions" option-value="id" option-label="label" emit-value map-options clearable label="从本人借用中申请转销" @input="setBorrowMaterial" />
      <q-select v-if="!form.borrow_id" v-model="form.material_id" :options="materialOptions" option-value="id" option-label="label" emit-value map-options label="选择在库物料" />
      <q-input v-model="form.reason" label="申请原因" type="textarea" />
      <q-file v-model="files" multiple use-chips label="附件（PDF、图片、Excel、TXT、DOCX）" accept=".pdf,.png,.jpg,.jpeg,.webp,.xls,.xlsx,.txt,.doc,.docx" />
    </q-card-section><q-card-actions align="right"><q-btn flat label="取消" v-close-popup /><q-btn color="primary" label="提交" @click="submit" /></q-card-actions></q-card></q-dialog>
    <attachment-preview v-model="viewerDlg" :url="viewerUrl" :file-name="viewerName" />
    <q-btn fab color="deep-orange" icon="add" class="fixed-bottom-right q-ma-lg" @click="formDlg = true" />
  </div>
</template>

<script>
import { getauth, postauth, baseurl } from 'boot/axios_request'
import { LocalStorage, Notify } from 'quasar'
import AttachmentPreview from 'components/AttachmentPreview.vue'
export default {
  name: 'LabResale',
  components: { AttachmentPreview },
  data () { return { rows: [], loading: false, borrowOptions: [], materialOptions: [], loadingChoices: false, formDlg: false, viewerDlg: false, viewerUrl: '', viewerName: '', files: [], form: { material_id: '', borrow_id: '', reason: '' }, columns: [{ name: 'material_id', label: '物料ID', field: 'material_id' }, { name: 'status', label: '状态', field: 'status' }, { name: 'reason', label: '原因', field: 'reason' }, { name: 'attachments', label: '附件', field: 'attachments' }, { name: 'action', label: '操作', field: 'action' }] } },
  computed: { isManager () { return ['Master', 'Admin', '总管', '管理员'].includes(LocalStorage.getItem('staff_type')) } },
  methods: {
    load () {
      this.loading = true
      getauth('labborrow/resale/').then(res => { this.rows = res.results || [] }).finally(() => { this.loading = false })
      this.loadingChoices = true
      Promise.all([getauth('labborrow/material/?status=in_stock&max_page=500'), getauth('labborrow/borrow/?status=borrowed&mine=1&max_page=500')]).then(([materials, borrows]) => {
        this.materialOptions = (materials.results || materials || []).map(item => ({ ...item, label: `${item.product_name} / ${item.serial_no}` }))
        this.borrowOptions = (borrows.results || borrows || []).map(item => ({ ...item, label: `${item.product_name} / ${item.serial_no}（应还 ${item.due_date}）` }))
      }).finally(() => { this.loadingChoices = false })
    },
    setBorrowMaterial (borrowId) {
      const borrow = this.borrowOptions.find(item => item.id === borrowId)
      this.form.material_id = borrow ? borrow.material_id : ''
    },
    submit () {
      const fd = new FormData()
      if (this.form.material_id) fd.append('material_id', this.form.material_id)
      if (this.form.borrow_id) fd.append('borrow_id', this.form.borrow_id)
      fd.append('reason', this.form.reason)
      this.files.forEach(f => fd.append('attachments', f))
      postauth('labborrow/resale/', fd).then(res => { Notify.create({ message: res.detail, color: 'positive' }); this.formDlg = false; this.load() })
    },
    review (row, action) { postauth('labborrow/resale/' + row.id + '/action/', { action }).then(() => { Notify.create({ message: '已处理', color: 'positive' }); this.load() }) },
    preview (url, name) { this.viewerUrl = /^https?:/.test(url) ? url : baseurl + url; this.viewerName = name || url; this.viewerDlg = true }
  },
  mounted () { this.load() }
}
</script>
