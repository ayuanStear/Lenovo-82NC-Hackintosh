/*
 * Intel ACPI Component Architecture
 * AML/ASL+ Disassembler version 20200925 (64-bit version)
 * Copyright (c) 2000 - 2020 Intel Corporation
 *
 * Disassembling to symbolic ASL+ operators
 *
 * Disassembly of ./SSDT-PEPD-82NC.aml
 *
 * Original Table Header:
 *     Signature        "SSDT"
 *     Length           0x0000006F (111)
 *     Revision         0x02
 *     Checksum         0xA9
 *     OEM ID           "LENOVO"
 *     OEM Table ID     "PEPD82NC"
 *     OEM Revision     0x00000001 (1)
 *     Compiler ID      "INTL"
 *     Compiler Version 0x20200925 (538970405)
 */
DefinitionBlock ("", "SSDT", 2, "LENOVO", "PEPD82NC", 0x00000001)
{
    External (_SB_.PEPD, DeviceObj)
    External (_SB_.PEPD.XSTA, MethodObj)    // 0 Arguments

    Scope (\_SB.PEPD)
    {
        Method (_STA, 0, NotSerialized)  // _STA: Status
        {
            If (_OSI ("Darwin"))
            {
                Return (0x0F)
            }

            Return (XSTA ())
        }
    }
}
