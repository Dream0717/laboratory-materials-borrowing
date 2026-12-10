<template>
  <div>
    <transition appear enter-active-class="animated fadeIn">
      <q-table
        class="my-sticky-header-column-table shadow-24 align-fix-table"
        :data="rows"
        row-key="id"
        :loading="loading"
        :columns="columns"
        flat
        bordered
        hide-bottom
        :pagination="{ rowsPerPage: 0 }"
        :table-style="{ height: height }"
      >
        <template v-slot:top>
          <q-btn-group push>
            <q-btn :label="$t('labborrow.todo_pending')" :outline="status !== 'pending'" color="primary" @click="setStatus('pending')" />
            <q-btn :label="$t('labborrow.todo_done')" :outline="status !== 'done'" color="secondary" @click="setStatus('done')" />
            <q-btn :label="$t('labborrow.all')" :outline="status !== ''" color="grey-8" @click="setStatus('')" />
            <q-btn :label="$t('refresh')" icon="refresh" @click="load" />
          </q-btn-group>
        </template>
        <template v-slot:body-cell-action="props">
          <q-td :props="props" class="text-center">
            <q-btn
              v-if="props.row.status === 'pending'"
              dense
              flat
              color="positive"
              :label="$t('labborrow.todo_complete')"
              @click="complete(props.row)"
            />
            <span v-else class="text-grey">{{ props.row.handled_by || '-' }}</span>
          </q-td>
        </template>
        <template v-slot:body-cell-attachment="props">
          <q-td :props="props" class="text-center">
            <a v-if="props.row.attachment" href="#" @click.prevent="preview(props.row)">{{ props.row.attachment_name || '预览附件' }}</a>
            <span v-else class="text-grey">-</span>
          </q-td>
        </template>
      </q-table>
    </transition>
    <attachment-preview v-model="previewOpen" :url="previewUrl" :file-name="previewName" />
  </div>
</template>

<script>
import { getauth, postauth, baseurl } from 'boot/axios_request'
import { Notify } from 'quasar'
import AttachmentPreview from 'components/AttachmentPreview.vue'

export default {
  name: 'PageTodo',
  components: { AttachmentPreview },
  data () {
    return {
      loading: false,
      height: this.$q.screen.height - 220 + 'px',
      status: 'pending',
      previewOpen: false,
      previewUrl: '',
      previewName: '',
      rows: [],
      columns: [
        { name: 'content', label: this.$t('labborrow.suggestion_content'), field: 'content', align: 'left' },
        { name: 'attachment', label: '附件', field: 'attachment_name', align: 'center' },
        { name: 'submitter_name', label: this.$t('labborrow.suggestion_submitter'), field: 'submitter_name', align: 'center' },
        { name: 'status_label', label: this.$t('labborrow.status'), field: 'status_label', align: 'center' },
        { name: 'create_time', label: this.$t('createtime'), field: 'create_time', align: 'center' },
        { name: 'handled_time', label: this.$t('labborrow.todo_handled_time'), field: 'handled_time', align: 'center' },
        { name: 'action', label: this.$t('action'), field: 'action', align: 'center' }
      ]
    }
  },
  methods: {
    attachmentUrl (path) {
      return /^https?:\/\//i.test(path) ? path : baseurl.replace(/\/$/, '') + (path.startsWith('/') ? path : '/' + path)
    },
    preview (row) {
      this.previewUrl = this.attachmentUrl(row.attachment)
      this.previewName = row.attachment_name || row.attachment
      this.previewOpen = true
    },
    setStatus (s) {
      this.status = s
      this.load()
    },
    load () {
      this.loading = true
      let url = 'labborrow/todo/'
      if (this.status) url += '?status=' + encodeURIComponent(this.status)
      getauth(url).then(res => {
        this.rows = res.results || []
        this.loading = false
      }).catch(() => {
        this.rows = []
        this.loading = false
      })
    },
    complete (row) {
      this.$q.dialog({
        title: this.$t('labborrow.todo_complete'),
        message: this.$t('labborrow.todo_complete_tip'),
        prompt: { model: '', type: 'text' },
        cancel: true,
        persistent: true
      }).onOk(remark => {
        postauth('labborrow/todo/' + row.id + '/complete/', { remark: remark || '' }).then(res => {
          Notify.create({ message: res.detail || '已办理', color: 'positive', icon: 'check' })
          this.load()
        })
      })
    }
  },
  mounted () {
    this.load()
  }
}
</script>

