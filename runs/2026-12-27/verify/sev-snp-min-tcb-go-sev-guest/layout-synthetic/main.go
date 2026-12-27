// 合成値だけを使う。実機のレポートではない。
// AMD 56860 の表3・表4の並びで REPORTED_TCB を作り、v0.15.0 がどう読むかを見る。
package main

import (
	"fmt"

	"github.com/google/go-sev-guest/kds"
)

func main() {
	rows := []struct {
		name  string
		fixed uint64 // AMD-SB-3059 の修正後の SNP の値
		shift uint   // SNP の値が入る最下位ビット（56860）
	}{
		{"EPYC 7003 (Milan)", 0x1F, 48},
		{"EPYC 9004 (Genoa)", 0x1E, 48},
		{"EPYC 9005 (Turin)", 0x08, 24},
	}
	for _, r := range rows {
		raw := kds.TCBVersion(r.fixed << r.shift)
		got := kds.DecomposeTCBVersion(raw)
		fmt.Printf("%s raw=0x%016x -> SnpSpl=0x%02X Spl5=0x%02X\n", r.name, uint64(raw), got.SnpSpl, got.Spl5)
		for _, min := range []uint8{0x08, 0x1E, 0x1F} {
			ok := kds.TCBPartsLE(kds.TCBParts{SnpSpl: min}, got)
			fmt.Printf("  min snp=0x%02X pass=%v\n", min, ok)
		}
	}
}
