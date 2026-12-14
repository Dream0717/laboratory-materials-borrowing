<template>
  <div class="q-pa-md" style="max-width: 720px">
    <q-card flat bordered class="shadow-24">
      <q-card-section>
        <div class="text-h6">{{ $t('about.title') }}</div>
        <div class="text-caption text-grey">{{ $t('about.subtitle') }}</div>
      </q-card-section>
      <q-separator />
      <q-card-section>
        <q-list dense>
          <q-item>
            <q-item-section>
              <q-item-label overline>{{ $t('about.product') }}</q-item-label>
              <q-item-label>{{ $t('index.webtitle') }}</q-item-label>
            </q-item-section>
          </q-item>
          <q-item>
            <q-item-section>
              <q-item-label overline>{{ $t('about.version') }}</q-item-label>
              <q-item-label>V1.0</q-item-label>
            </q-item-section>
          </q-item>
          <q-item>
            <q-item-section>
              <q-item-label overline>{{ $t('about.vendor') }}</q-item-label>
              <q-item-label>HIKROBOT 海康机器人</q-item-label>
            </q-item-section>
          </q-item>
        </q-list>
      </q-card-section>
      <q-separator />
      <q-card-section>
        <div class="text-subtitle2 q-mb-sm">{{ $t('about.intro_title') }}</div>
        <p class="about-text">{{ $t('about.intro') }}</p>
        <div class="text-subtitle2 q-mb-sm q-mt-md">{{ $t('about.features_title') }}</div>
        <ul class="about-list">
          <li v-for="(item, idx) in featureItems" :key="idx">{{ item }}</li>
        </ul>
      </q-card-section>
      <q-separator />
      <q-card-section class="text-caption text-grey">
        {{ $t('about.footer') }}
      </q-card-section>
    </q-card>
  </div>
</template>

<script>
export default {
  name: 'AboutPage',
  computed: {
    featureItems () {
      return [
        this.$t('about.feature_1'),
        this.$t('about.feature_2'),
        this.$t('about.feature_3'),
        this.$t('about.feature_4'),
        this.$t('about.feature_5')
      ]
    }
  }
}
</script>

<style scoped>
.about-text {
  margin: 0;
  line-height: 1.7;
  white-space: pre-line;
}
.about-list {
  margin: 0;
  padding-left: 1.2rem;
  line-height: 1.8;
}
</style>
