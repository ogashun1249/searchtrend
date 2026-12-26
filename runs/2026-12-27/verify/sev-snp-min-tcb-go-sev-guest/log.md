# log: go-sev-guest v0.15.0 / 最小 TCB

最終版のコードで通しで実行し直した記録。出力はそのまま。GOPATH は作業場所の downloads/gopath、W は作業場所。

## 環境
```console
$ go version; . /etc/os-release; echo $PRETTY_NAME; uname -rm; ls /dev/sev-guest /dev/sev
go version go1.27.5 linux/amd64
Ubuntu 24.04.5 LTS
6.18.44-fc-v5705 x86_64
ls: cannot access '/dev/sev-guest': No such file or directory
ls: cannot access '/dev/sev': No such file or directory
(exit=2)
```

## 取得先と照合の設定
```console
$ cd $W/example; go env GOPROXY GOSUMDB GONOSUMDB GOPRIVATE
https://proxy.golang.org,direct
sum.golang.org


(exit=0)
```

## 空のディレクトリから作り直す（main.go だけ置いた状態）
```console
$ cd $W/downloads/clean1 && go mod init example.com/snpcheck && go get github.com/google/go-sev-guest@v0.15.0 && go mod tidy && go mod verify && grep go-sev-guest go.sum && go run .
go: creating new go.mod: module example.com/snpcheck
go: to add module requirements and sums:
	go mod tidy
go: added github.com/google/go-sev-guest v0.15.0
all modules verified
github.com/google/go-sev-guest v0.15.0 h1:Xzfut5mbhcVb7TyPiyc5PolLUzdai7VH3QpyvXwcW9Y=
github.com/google/go-sev-guest v0.15.0/go.mod h1:SK9vW+uyfuzYdVN0m8BShL3OQCtXZe/JPF7ZkpD3760=
report version=2 reported_tcb=0x4405000000000002
bootloader=2 tee=0 snp=5 microcode=68
verify: OK
min snp=0x04: OK
min snp=0x05: OK
min snp=0x06: NG: the report's REPORTED_TCB {BlSpl:2 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:5 UcodeSpl:68} is lower than the policy minimum TCB {BlSpl:0 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:6 UcodeSpl:0} in at least one component
min snp=0x1F: NG: the report's REPORTED_TCB {BlSpl:2 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:5 UcodeSpl:68} is lower than the policy minimum TCB {BlSpl:0 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:31 UcodeSpl:0} in at least one component
(exit=0)
```

## example/ の go.sum と一致するか
```console
$ cmp $W/downloads/clean1/go.sum $W/example/go.sum && echo same
same
(exit=0)
```

## ネットワークを切った名前空間で実行
```console
$ cd $W/example && go build -o ../downloads/snpcheck . && unshare -rn ../downloads/snpcheck
report version=2 reported_tcb=0x4405000000000002
bootloader=2 tee=0 snp=5 microcode=68
verify: OK
min snp=0x04: OK
min snp=0x05: OK
min snp=0x06: NG: the report's REPORTED_TCB {BlSpl:2 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:5 UcodeSpl:68} is lower than the policy minimum TCB {BlSpl:0 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:6 UcodeSpl:0} in at least one component
min snp=0x1F: NG: the report's REPORTED_TCB {BlSpl:2 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:5 UcodeSpl:68} is lower than the policy minimum TCB {BlSpl:0 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:31 UcodeSpl:0} in at least one component
(exit=0)
```

## 対照（証明書なし・改変・Product 未指定・最小 TCB 未指定・Options が空）
```console
$ cd $W/controls && go test -count=1 -v .
=== RUN   TestControls
    main_test.go:35: no certs: missing VCEK certificate
    main_test.go:39: SNP byte before: 5
    main_test.go:42: SNP byte altered, signature check: report signature verification error: x509: ECDSA verification failure
    main_test.go:46: Product unset: <nil>
    main_test.go:49: sample policy: {ABIMinor:0 ABIMajor:0 SMT:true MigrateMA:false Debug:true SingleSocket:false CXLAllowed:false MemAES256XTS:false RAPLDis:false CipherTextHidingDRAM:false PageSwapDisable:false}
    main_test.go:50: validate, no MinimumTCB: <nil>
    main_test.go:51: validate, zero Options: found unauthorized debug capability
    main_test.go:52: mitigation vectors: launch=0x0 current=0x0
--- PASS: TestControls (0.00s)
PASS
ok  	example.com/controls	0.007s
(exit=0)
```

## 合成値: 製品ごとの TCB の並びと v0.15.0 の読み方（実機のレポートではない）
```console
$ cd $W/layout-synthetic && go run .
EPYC 7003 (Milan) raw=0x001f000000000000 -> SnpSpl=0x1F Spl5=0x00
  min snp=0x08 pass=true
  min snp=0x1E pass=true
  min snp=0x1F pass=true
EPYC 9004 (Genoa) raw=0x001e000000000000 -> SnpSpl=0x1E Spl5=0x00
  min snp=0x08 pass=true
  min snp=0x1E pass=true
  min snp=0x1F pass=false
EPYC 9005 (Turin) raw=0x0000000008000000 -> SnpSpl=0x00 Spl5=0x08
  min snp=0x08 pass=false
  min snp=0x1E pass=false
  min snp=0x1F pass=false
(exit=0)
```

## v0.15.0 のソース: SNP の値の位置
```console
$ grep -n "SnpSpl) <<\|SnpSpl:.*>>" $GOPATH/pkg/mod/github.com/google/go-sev-guest@v0.15.0/kds/kds.go
235:			(uint64(parts.SnpSpl) << 48) |
249:		SnpSpl:   uint8((uint64(tcb) >> 48) & 0xff),
(exit=0)
```

## 上流 main（未リリース。読んだだけで実行していない）
```console
$ cd $W/example && go list -m -versions github.com/google/go-sev-guest | tr " " "\n" | tail -1; go list -m github.com/google/go-sev-guest@main; grep -n "raw >> 24\|raw >> 48\|case \"Turin\"" $W/downloads/main_kds.go
v0.15.0
github.com/google/go-sev-guest v0.15.1-0.20261211215131-5461d8aa4b86
275:		Spl5:     uint8((raw >> 24) & 0xff),
278:		SnpSpl:   uint8((raw >> 48) & 0xff),
412:		SnpSpl:   uint8((raw >> 24) & 0xff),
415:		Spl7:     uint8((raw >> 48) & 0xff),
490:	case "Turin":
1054:	case "Turin":
(exit=0)
```

## AMD 56860（公式サイトから取得。公開チェックサムは見つけておらず照合できず）
```console
$ cd $W/downloads && sha256sum 56860.pdf && sed -n 697,731p 56860.txt
771b330961d8aa95892813cee82b782756a2943cebd33a371858c206001b6faf  56860.pdf
The TCB_VERSION structure is described in Table 3 for processors formerly codenamed “Turin”
with Family 1Ah and Models 90h-AFh and Models C0h-CFh.

Table 3. Structure of the TCB_VERSION Field for “Turin” based programs
  Bits            Field                                         Description
 63:56      MICROCODE            •     Lowest current patch level of all cores
 55:32      -                    •     Reserved
 31:24      SNP                  •     Version of the SNP firmware
                                 •     Security Version Number (SVN) of SNP firmware
 23:16      TEE                  •     Current PSP OS version
                                 •     SVN of PSP operating system
 15:8       BOOT_LOADER          •     Current bootloader version
                                 •     SVN of PSP bootloader
 7:0        FMC                  •     Current FMC fw version
                                 •     SVN of FMC fw


The TCB_VERSION structure is described in Table 4 for processors formerly codenamed
“Genoa” with Family 1Ah Models 00h-1Fh and for “Milan” with family 19h Models 00h-0Fh.

Table 4. Structure of the TCB_VERSION Field for “Genoa” and “Milan” based programs
  Bits            Field                                         Description
 63:56      MICROCODE            •     Lowest current patch level of all cores
 55:48      SNP                  •     Version of the SNP firmware
                                 •     Security Version Number (SVN) of SNP firmware
 47:16      -                    •     Reserved
 15:8       TEE                  •     Current PSP OS version
                                 •     SVN of PSP operating system
 7:0        BOOT_LOADER          •     Current bootloader version
                                 •     SVN of PSP bootloader



                                     Data Structures and Encodings                                     21
 56860    Rev. 1.58   May 2025                   SEV Secure Nested Paging Firmware ABI Specification
(exit=0)
```

## 見本の VCEK 証明書
```console
$ openssl x509 -inform DER -in $GOPATH/pkg/mod/github.com/google/go-sev-guest@v0.15.0/verify/testdata/vcek.testcer -noout -subject -dates
subject=OU = Engineering, C = US, L = Santa Clara, ST = CA, O = Advanced Micro Devices, CN = SEV-VCEK
notBefore=Sep 24 00:55:28 2022 GMT
notAfter=Sep 24 00:55:28 2029 GMT
(exit=0)
```
