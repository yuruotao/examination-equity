<script setup>
defineProps({ exam: String })
</script>
<template>
  <svg
    viewBox="0 0 224 154"
    fill="none"
    stroke="currentColor"
    stroke-linejoin="round"
    stroke-linecap="round"
    stroke-width="1.15"
    aria-hidden="true"
  >
    <defs>
      <pattern
        :id="'h' + exam"
        width="3.5"
        height="3.5"
        patternUnits="userSpaceOnUse"
        patternTransform="rotate(27)"
      >
        <path d="M0 0V4" stroke-width="1.1" opacity=".6" />
      </pattern>
      <g :id="'tree' + exam">
        <path
          d="M-2 0 Q2-28-3-53M-2-11l-14-16m15 9 14-17M0-28l-11-13m10 9 6-11"
        />
        <path
          v-for="i in 16"
          :key="i"
          :transform="
            'translate(' +
            Math.cos(i * 12) * 14 * Math.sin(i * 0.35) +
            ',' +
            (-20 - i * 2.25) +
            ') rotate(' +
            i * 24 +
            ')'
          "
          d="M-9 1q-3-4 3-5q0-5 6-2q5-5 6 1q8 1 2 6q2 5-5 4q-1 4-6 0q-5 3-6-4Z"
          :fill="'url(#h' + exam + ')'"
          stroke-width=".6"
        />
      </g>
    </defs>
    <circle
      cx="136"
      cy="84"
      r="68"
      fill="currentColor"
      opacity=".09"
      stroke="none"
    />
    <g opacity=".58" stroke-width=".85">
      <path
        d="M31 58h41m-30 4h14m106-33h48m-24-4h23m-54 9h22M44 37q6-1 9 4q1-5 8-6m5-10q6 0 9 4q1-5 6-6m102 26q6-1 8 3q3-5 8-5"
      />
      <path
        v-for="j in 5"
        :key="j"
        :d="
          'M' +
          (18 + Math.sin(j * 8) * 16) +
          ' ' +
          (138 + j * 2.7) +
          'h' +
          (192 + (j % 2) * 12)
        "
        opacity=".7"
      />
    </g>
    <template v-if="exam === 'college'">
      <use
        :href="'#tree' + exam"
        transform="translate(38 137) scale(.76)"
        opacity=".55"
      />
      <use
        :href="'#tree' + exam"
        transform="translate(204 139) scale(1.12)"
        opacity=".75"
      />
      <path
        d="M42 138V97H194V138M38 97L57 82H183L199 97ZM62 82V71H179V82"
        fill="var(--paper)"
      />
      <path d="M39 98h162m-158 4h151m-151 31h151M61 83h122M46 93h148" />
      <path
        v-for="i in 26"
        :key="i"
        :d="'M' + (53 + i * 4.9) + ' 83l' + (i - 13) * 0.7 + ' 10'"
        stroke-width=".65"
      />
      <g
        v-for="x in [49, 68, 157, 176]"
        :key="x"
        :transform="'translate(' + x + ' 107)'"
      >
        <path
          d="M0 26V0h12v26M3 0v26m3 0V0m3 0v26M0 7h12M0 14h12M0 21h12"
          :fill="'url(#h' + exam + ')'"
        />
      </g>
      <path d="M83 137V63H153V137Z" fill="var(--paper)" />
      <path
        d="M79 138v-6h6V67h8v66h4v5m41-1v-5h5V67h8v66h4v5M96 137V84h43v53M101 137v-29a16 16 0 0132 0v29Z"
        :fill="'url(#h' + exam + ')'"
      />
      <path d="M107 137v-29a12 12 0 0123 0v29Z" fill="var(--paper)" />
      <path
        d="M92 37q-1 9-29 17q14 10 54 10t54-10q-27-6-29-17Z"
        fill="var(--paper)"
      />
      <path
        v-for="i in 21"
        :key="i"
        :d="
          'M' +
          (90 + i * 2.45) +
          ' 38q' +
          (i - 11) * 0.55 +
          ' 12 ' +
          (i - 11) * 2.47 +
          ' ' +
          (20 - Math.abs(11 - i) * 0.5)
        "
        stroke-width=".85"
      />
      <path
        d="M61 52q10 8 56 8t56-8M63 55q14 12 54 12t54-12M88 34h59M91 37h53M80 69h76M79 72h77M83 80h70M83 84h70m-50-12v9h29v-9M97 88h42M60 138h112m-101 3h91"
      />
      <path d="M107 76h21M88 87v43m59 0V87" stroke-width="1.8" />
      <use :href="'#tree' + exam" transform="translate(47 142) scale(.62)" />
      <use :href="'#tree' + exam" transform="translate(188 143) scale(.61)" />
    </template>
    <template v-else-if="exam === 'graduate'">
      <g
        v-for="(y, i) in [113, 94, 75]"
        :key="y"
        :transform="'translate(' + (43 + (i % 2) * 13) + ' ' + y + ')'"
      >
        <path d="M0 0l84-13 65 10-77 20L3 14Q-5 8 0 0Z" fill="var(--paper)" />
        <path
          d="M3 0l67 10 78-14q-3 5 0 13L69 25 2 15Q-6 9 3 0Z"
          fill="var(--paper)"
        />
        <path
          d="M3 0l67 10q-4 8 0 15L2 15Q-5 9 3 0Z"
          :fill="'url(#h' + exam + ')'"
        />
        <path
          d="M69 12l80-15M69 22l79-15M7 2q-5 6 0 13m51-6q-4 7 0 13M13 6l34 5m-34-2l23 4M83 13l57-11M76 18l35-7"
          stroke-width=".85"
        />
      </g>
      <path d="M79 49v26q40 24 82-1V47Z" fill="var(--paper)" />
      <path d="M79 49v26q40 24 82-1V47Z" :fill="'url(#h' + exam + ')'" />
      <path
        d="M44 41l77-21 77 21-77 25Z"
        fill="var(--paper)"
        stroke-width="1.7"
      />
      <path
        d="M46 45l75 24 75-24m-109 9 34 10 65-21M121 42l55 9v26m-3-4 2-20-54-10"
      />
      <ellipse cx="120" cy="41" rx="5" ry="2" fill="currentColor" />
      <circle cx="176" cy="77" r="3" fill="currentColor" />
      <path
        d="M176 79l-6 22q5 4 13 0l-6-22m-2 2-2 20m4-17v17m1-15 2 14"
        fill="var(--paper)"
      />
    </template>
    <template v-else>
      <use
        :href="'#tree' + exam"
        transform="translate(35 139) scale(.9)"
        opacity=".7"
      />
      <use
        :href="'#tree' + exam"
        transform="translate(206 139) scale(1.16)"
        opacity=".7"
      />
      <path d="M36 135V76h163v59Z" fill="var(--paper)" />
      <path
        d="M33 76h168m-163-4h160M37 81h161M37 86h161M37 123h161M37 129h161"
      />
      <g
        v-for="x in [41, 55, 173, 187]"
        :key="x"
        :transform="'translate(' + x + ' 92)'"
      >
        <path
          d="M0 0h7v24H0zM3 0v24M0 9h7M-3 26h13"
          :fill="'url(#h' + exam + ')'"
        />
      </g>
      <path d="M69 133V63h98v70Z" fill="var(--paper)" />
      <path d="M69 133V63h98v70Z" :fill="'url(#h' + exam + ')'" />
      <path d="M57 63l60-31 60 31v6H57z" fill="var(--paper)" />
      <path
        d="M60 63h114L117 35ZM71 60h92l-46-21Zm-13 5h118m-110 5v7h102v-7m-101 5h100"
      />
      <circle cx="117" cy="51.5" r="5.8" />
      <circle cx="117" cy="51.5" r="3.7" />
      <g
        v-for="x in [69, 86, 103, 120, 137, 154]"
        :key="x"
        :transform="'translate(' + x + ' 78)'"
      >
        <path d="M0 0h13v4h-2l1 42h2v4H-1v-4h2L2 4H0Z" fill="var(--paper)" />
        <path d="M1 4h11M1 46h11M5 6l-1 38M8 6l1 38M1 1h11" stroke-width=".8" />
      </g>
      <path
        d="M25 136h185M65 129h105v3H65zm-4 3h113v4H61zm-5 4h123v4H56z"
        fill="var(--paper)"
      />
      <use :href="'#tree' + exam" transform="translate(37 143) scale(.5)" />
      <use :href="'#tree' + exam" transform="translate(195 142) scale(.59)" />
    </template>
  </svg>
</template>
